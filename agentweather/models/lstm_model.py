"""Deep-learning family: one LSTM (PyTorch) per public metric over the last 24 hours of features."""
from __future__ import annotations

import io
import logging
import os

import numpy as np
import pandas as pd

from .. import config
from ..features import SEQ_FEATURES, TARGET_PREFIX

log = logging.getLogger(__name__)
SEQ_LEN = 24


def _windows(arr: np.ndarray, rows: np.ndarray) -> np.ndarray:
    """(n, f) array -> (len(rows), SEQ_LEN, f) windows ending at each row."""
    idx = rows[:, None] + np.arange(-SEQ_LEN + 1, 1)[None, :]
    return arr[idx]


class _MetricLSTM:
    """One LSTM network producing the target(s) of a single metric."""
    name = "lstm"

    def __init__(self, hidden: int = 64, epochs: int = config.LSTM_EPOCHS, seed: int = 42):
        self.hidden, self.epochs, self.seed = hidden, epochs, seed
        self.targets: list[str] = []
        self.state: bytes | None = None

    # ------------------------------------------------------------------ helpers
    def _net(self, n_in: int, n_out: int):
        import torch.nn as nn

        class Net(nn.Module):
            def __init__(self):
                super().__init__()
                self.lstm = nn.LSTM(n_in, self_.hidden, num_layers=2, batch_first=True, dropout=0.1)
                self.head = nn.Sequential(nn.Dropout(0.1), nn.Linear(self_.hidden, n_out))

            def forward(self, x):
                h, _ = self.lstm(x)
                return self.head(h[:, -1, :])

        self_ = self
        return Net()

    def _base(self, frame: pd.DataFrame) -> np.ndarray:
        """Persistence values; regression outputs are learned as residuals over them (0 for rain prob.)."""
        if not getattr(self, "residual", False):
            return np.zeros((len(frame), len(self.targets)))
        cols = [np.zeros(len(frame)) if t in config.CLASSIFICATION_TARGETS
                else frame[config.TARGETS[t]].to_numpy(dtype=float) for t in self.targets]
        return np.nan_to_num(np.column_stack(cols))

    def _x(self, frame: pd.DataFrame) -> np.ndarray:
        X = frame[SEQ_FEATURES].astype(float).ffill().bfill().fillna(0.0).to_numpy()
        return ((X - self.x_mean) / self.x_std).astype(np.float32)

    # ------------------------------------------------------------------ fit
    def fit(self, frame: pd.DataFrame, targets: list[str]) -> "LSTMFamily":
        import torch

        torch.manual_seed(self.seed)
        np.random.seed(self.seed)
        torch.set_num_threads(max(1, os.cpu_count() or 1))
        self.targets = targets
        self.residual = True
        Xraw = frame[SEQ_FEATURES].astype(float)
        self.x_mean = Xraw.mean().to_numpy()
        self.x_std = Xraw.std().replace(0, 1).fillna(1).to_numpy()
        Y = frame[[TARGET_PREFIX + t for t in targets]].astype(float).to_numpy() - self._base(frame)
        self.y_mean = np.nanmean(Y, axis=0)
        self.y_std = np.where(np.nanstd(Y, axis=0) > 0, np.nanstd(Y, axis=0), 1.0)
        X = self._x(frame)
        rows = np.arange(SEQ_LEN - 1, len(frame))
        rows = rows[~np.isnan(Y[rows]).any(axis=1)]
        Xs = torch.tensor(_windows(X, rows))
        Ys = torch.tensor(((Y[rows] - self.y_mean) / self.y_std).astype(np.float32))
        n_val = max(1, int(len(rows) * 0.1))  # last 10% of TRAIN for early stopping
        Xtr, Ytr, Xes, Yes = Xs[:-n_val], Ys[:-n_val], Xs[-n_val:], Ys[-n_val:]

        net = self._net(X.shape[1], len(targets))
        opt = torch.optim.Adam(net.parameters(), lr=1e-3)
        loss_fn = torch.nn.MSELoss()
        best, best_state, patience = float("inf"), None, 0
        for epoch in range(self.epochs):
            net.train()
            perm = torch.randperm(len(Xtr))
            for i in range(0, len(Xtr), 128):
                b = perm[i:i + 128]
                opt.zero_grad()
                loss = loss_fn(net(Xtr[b]), Ytr[b])
                loss.backward()
                torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0)
                opt.step()
            net.eval()
            with torch.no_grad():
                v = loss_fn(net(Xes), Yes).item()
            log.info("LSTM epoch %d  early-stop loss %.4f", epoch + 1, v)
            if v < best - 1e-4:
                best, patience = v, 0
                best_state = {k: t.clone() for k, t in net.state_dict().items()}
            else:
                patience += 1
                if patience >= 4:
                    break
        if best_state is not None:
            net.load_state_dict(best_state)
        buf = io.BytesIO()
        torch.save(net.state_dict(), buf)
        self.state, self.n_in = buf.getvalue(), X.shape[1]
        return self

    # ------------------------------------------------------------------ predict
    def predict(self, frame: pd.DataFrame, rows: np.ndarray) -> pd.DataFrame:
        import torch

        out = pd.DataFrame(index=frame.index[rows], columns=self.targets, dtype=float)
        ok = rows[rows >= SEQ_LEN - 1]
        if len(ok) == 0 or self.state is None:
            return out
        net = self._net(self.n_in, len(self.targets))
        net.load_state_dict(torch.load(io.BytesIO(self.state), weights_only=True))
        net.eval()
        with torch.no_grad():
            pred = net(torch.tensor(_windows(self._x(frame), ok))).numpy()
        pred = pred * self.y_std + self.y_mean + self._base(frame)[ok]
        out.loc[frame.index[ok], self.targets] = pred
        for t in self.targets:
            if t in config.CLASSIFICATION_TARGETS:
                out[t] = out[t].clip(0, 1)
        return out


class LSTMFamily:
    """Deep-learning family: a separate LSTM for every metric (e.g. the wind LSTM outputs speed and
    direction sin/cos; the precipitation LSTM outputs mm and rain probability)."""
    name = "lstm"

    def __init__(self, epochs: int = config.LSTM_EPOCHS):
        self.epochs = epochs
        self.nets: dict[str, _MetricLSTM] = {}

    def fit(self, frame: pd.DataFrame, targets: list[str]) -> "LSTMFamily":
        for metric, mtargets in config.METRIC_TARGETS.items():
            mt = [t for t in mtargets if t in targets]
            if mt:
                log.info("Training LSTM for %s", metric)
                self.nets[metric] = _MetricLSTM(epochs=self.epochs).fit(frame, mt)
        return self

    def predict(self, frame: pd.DataFrame, rows: np.ndarray) -> pd.DataFrame:
        parts = [net.predict(frame, rows) for net in self.nets.values()]
        return pd.concat(parts, axis=1) if parts else pd.DataFrame(index=frame.index[rows])