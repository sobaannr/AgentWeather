"""Statistical family: SARIMAX with Fourier exogenous terms (daily + yearly seasonality).
One SARIMAX per target series; the rain probability is derived from the precipitation model.

The 24-step-ahead forecast from *every* origin is computed in one vectorised pass over the
Kalman filter's predicted states:  y(t+24|t) = Z T^23 a(t+1|t) + x(t+24)' beta
(no state intercept because the constant lives in the exogenous regressors).
"""
from __future__ import annotations

import logging
import warnings

import numpy as np
import pandas as pd

from .. import config

log = logging.getLogger(__name__)
ORDER = (2, 0, 1)


def fourier_exog(ts: pd.DatetimeIndex) -> pd.DataFrame:
    local = ts.tz_localize("UTC").tz_convert(config.TIMEZONE)
    h = local.hour.to_numpy() + local.minute.to_numpy() / 60
    doy = local.day_of_year.to_numpy()
    return pd.DataFrame({
        "f_const": 1.0,
        "f_d1s": np.sin(2 * np.pi * h / 24), "f_d1c": np.cos(2 * np.pi * h / 24),
        "f_d2s": np.sin(4 * np.pi * h / 24), "f_d2c": np.cos(4 * np.pi * h / 24),
        "f_ys": np.sin(2 * np.pi * doy / 365.25), "f_yc": np.cos(2 * np.pi * doy / 365.25),
    }, index=ts)


class SarimaxFamily:
    name = "sarimax"

    def __init__(self):
        self.params: dict[str, pd.Series] = {}

    def fit(self, frame: pd.DataFrame, targets: list[str]) -> "SarimaxFamily":
        from statsmodels.tsa.statespace.sarimax import SARIMAX

        tail = frame.iloc[-config.SARIMAX_TRAIN_DAYS * 24:]
        X = fourier_exog(tail.index)
        for t in targets:
            if t in config.CLASSIFICATION_TARGETS:
                continue  # rain probability comes from the precipitation model's predictive distribution
            y = tail[config.TARGETS[t]].astype(float).to_numpy()
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    res = SARIMAX(y, exog=X.to_numpy(), order=ORDER, trend="n",
                                  enforce_stationarity=False, enforce_invertibility=False).fit(disp=False, maxiter=60)
                self.params[t] = pd.Series(res.params, index=res.model.param_names)
            except Exception as e:  # noqa: BLE001
                log.warning("SARIMAX fit failed for %s: %s", t, e)
        return self

    def predict(self, frame: pd.DataFrame, rows: np.ndarray) -> pd.DataFrame:
        from statsmodels.tsa.statespace.sarimax import SARIMAX

        out = pd.DataFrame(index=frame.index[rows])
        X = fourier_exog(frame.index).to_numpy()
        Xf = fourier_exog(frame.index + pd.Timedelta(hours=config.HORIZON)).to_numpy()
        k_exog = X.shape[1]
        for t, params in self.params.items():
            y = frame[config.TARGETS[t]].astype(float).to_numpy()
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                mod = SARIMAX(y, exog=X, order=ORDER, trend="n",
                              enforce_stationarity=False, enforce_invertibility=False)
                res = mod.filter(params.to_numpy())
            fr = res.filter_results
            T = fr.transition[:, :, 0]
            Z = fr.design[:, :, 0]
            Th = np.linalg.matrix_power(T, config.HORIZON - 1)
            a = Th @ fr.predicted_state[:, rows + 1]
            beta = params.to_numpy()[:k_exog]
            out[t] = (Z @ a).ravel() + Xf[rows] @ beta
            if t == "precipitation":
                out["rain"] = self._rain_probability(fr, T, Th, Z, rows, out[t].to_numpy())
        return out

    @staticmethod
    def _rain_probability(fr, T, Th, Z, rows, mean) -> np.ndarray:
        """P(precipitation >= threshold) from the Gaussian 24 h-ahead predictive distribution.
        Var = Z (T^23 P(t+1|t) T^23' + sum_j T^j RQR' T^j') Z' + H."""
        from scipy.stats import norm

        R, Q = fr.selection[:, :, 0], fr.state_cov[:, :, 0]
        rqr = R @ Q @ R.T
        C, Tj = np.zeros_like(T), np.eye(T.shape[0])
        for _ in range(config.HORIZON - 1):
            C += Tj @ rqr @ Tj.T
            Tj = Tj @ T
        P1 = fr.predicted_state_cov[:, :, rows + 1]
        P24 = np.einsum("ij,jkm,lk->ilm", Th, P1, Th) + C[:, :, None]
        z = Z[0]
        var = np.einsum("i,ijm,j->m", z, P24, z) + float(fr.obs_cov[0, 0, 0])
        sd = np.sqrt(np.clip(var, 1e-6, None))
        return 1 - norm.cdf((config.RAIN_THRESHOLD_MM - mean) / sd)
