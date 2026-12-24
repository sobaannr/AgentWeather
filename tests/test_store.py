"""Hopsworks storage and retraining limits, tested against an in-memory fake of the client."""
import sys
import types

import pandas as pd
import pytest

from agentweather import config, ingest, store as store_mod, training
from agentweather.agents import drift_agent, notify
from agentweather.store import DIRECT_VERSION, JOB_VERSION, HopsworksStore, StoreReadError

NAME = "agent_runs"
T0 = pd.Timestamp("2026-12-20 10:00")


def rows(*ids, value=1.0):
    return pd.DataFrame({"run_id": list(ids), "started_at": [T0] * len(ids), "value": value})


class HTTPError(Exception):
    def __init__(self, status):
        super().__init__(f"HTTP {status}")
        self.response = types.SimpleNamespace(status_code=status)


class FakeFG:
    def __init__(self, fs, name, version, data=None):
        self.fs, self.name, self.version, self.data = fs, name, version, data
        self.statistics_config, self.jobs, self.fail_read, self.fail_insert = None, 0, False, False

    def update_statistics_config(self):
        pass

    def insert(self, df, write_options=None):
        self.fs.tables[(self.name, self.version)] = self
        if self.fail_insert or self.fs.fail_insert:
            raise RuntimeError("storage unreachable")
        if self.version == JOB_VERSION:
            self.jobs += 1
        self.data = df if self.data is None else pd.concat([self.data, df], ignore_index=True)

    def read(self):
        if self.fail_read:
            raise RuntimeError("query service disabled")
        return self.data.copy()

    def delete(self):
        self.fs.tables.pop((self.name, self.version))


class FakeFS:
    def __init__(self):
        self.tables, self.created, self.fail_insert, self.down = {}, [], False, False

    def get_feature_group(self, name, version):
        if self.down:
            raise HTTPError(503)
        if (name, version) not in self.tables:
            raise HTTPError(404)
        return self.tables[(name, version)]

    def create_feature_group(self, name, version, **kw):
        self.created.append({"name": name, "version": version, **kw})
        return FakeFG(self, name, version)

    get_or_create_feature_group = create_feature_group


@pytest.fixture
def hw(monkeypatch):
    """A HopsworksStore on the fake client, on a machine that can save directly."""
    s = object.__new__(HopsworksStore)
    s.fs, s._fgs, s._mr = FakeFS(), {}, None
    monkeypatch.setattr(HopsworksStore, "_can_write_direct", staticmethod(lambda: True))
    return s


def add_v1(s, data):
    s.fs.tables[(NAME, JOB_VERSION)] = fg = FakeFG(s.fs, NAME, JOB_VERSION, store_mod._prepare(data))
    return fg


def test_first_direct_save_copies_history_without_a_job(hw):
    v1 = add_v1(hw, rows("a", "b"))
    hw.insert(NAME, rows("b", "c", value=2.0))
    assert hw.fs.created[0]["version"] == DIRECT_VERSION
    assert hw.fs.created[0]["time_travel_format"] == "DELTA" and hw.fs.created[0]["stream"] is False
    out = hw.read(NAME, strict=True).set_index("run_id")["value"]
    assert out.to_dict() == {"a": 1.0, "b": 2.0, "c": 2.0}
    assert v1.jobs == 0 and len(v1.data) == 2  # the original table is left as it was
    hw.insert(NAME, rows("d"))
    assert len(hw.fs.created) == 1 and len(hw.read(NAME)) == 4


def test_unreadable_history_blocks_the_copy(hw):
    add_v1(hw, rows("a")).fail_read = True
    with pytest.raises(RuntimeError):
        hw.insert(NAME, rows("b"))
    assert (NAME, DIRECT_VERSION) not in hw.fs.tables and not hw.fs.created


def test_failed_first_save_does_not_hide_history(hw):
    add_v1(hw, rows("a"))
    hw.fs.fail_insert = True
    with pytest.raises(RuntimeError):
        hw.insert(NAME, rows("b"))
    assert (NAME, DIRECT_VERSION) not in hw.fs.tables
    assert list(hw.read(NAME)["run_id"]) == ["a"]


def test_failed_later_save_keeps_the_direct_table(hw):
    hw.insert(NAME, rows("a"))
    hw.fs.fail_insert = True
    with pytest.raises(RuntimeError):
        hw.insert(NAME, rows("b"))
    assert list(hw.read(NAME)["run_id"]) == ["a"]


def test_windows_uses_the_job_table_until_a_direct_one_exists(hw, monkeypatch):
    v1 = add_v1(hw, rows("a"))
    monkeypatch.setattr(HopsworksStore, "_can_write_direct", staticmethod(lambda: False))
    hw.insert(NAME, rows("b"))
    assert v1.jobs == 1 and len(v1.data) == 2
    hw.fs.tables[(NAME, DIRECT_VERSION)] = FakeFG(hw.fs, NAME, DIRECT_VERSION, store_mod._prepare(rows("a")))
    with pytest.raises(RuntimeError, match="GitHub Actions"):
        hw.insert(NAME, rows("c"))


def test_reader_notices_a_new_direct_table(hw):
    add_v1(hw, rows("a"))
    assert len(hw.read(NAME)) == 1
    hw.fs.tables[(NAME, DIRECT_VERSION)] = FakeFG(hw.fs, NAME, DIRECT_VERSION, store_mod._prepare(rows("a", "b")))
    assert len(hw.read(NAME)) == 2


def test_strict_read_separates_missing_from_unreadable(hw):
    assert hw.read(NAME, strict=True).empty  # does not exist
    add_v1(hw, rows("a")).fail_read = True
    assert hw.read(NAME).empty
    with pytest.raises(StoreReadError):
        hw.read(NAME, strict=True)
    hw.fs.down = True
    with pytest.raises(StoreReadError):
        hw.exists(NAME)


def test_registry_outage_is_not_a_missing_model(hw):
    def registry(status):
        def get_models(name):
            raise HTTPError(status)
        return types.SimpleNamespace(get_models=get_models)
    hw._mr = registry(404)
    assert hw.latest_model() is None
    hw._mr = registry(503)
    with pytest.raises(StoreReadError):
        hw.latest_model()


def test_unreadable_store_never_triggers_a_backfill(monkeypatch):
    class Broken:
        def read(self, *a, strict=False, **k):
            if strict:
                raise StoreReadError("down")
            return pd.DataFrame()
    monkeypatch.setattr(ingest, "get_store", lambda: Broken())
    monkeypatch.setattr(ingest, "backfill", lambda *a, **k: pytest.fail("backfill started"))
    with pytest.raises(StoreReadError):
        ingest.hourly()


# ------------------------------------------------------------------ retraining limits
def run_training_cli(monkeypatch, age, *args):
    """Run the training command line with a last training ``age`` hours ago; did it train?"""
    import runpy

    calls = []
    summary = {"promoted": False}
    monkeypatch.setattr(training, "hours_since_training", lambda: age)
    monkeypatch.setattr(training, "run_training", lambda reason: calls.append(reason) or summary)
    monkeypatch.setattr(sys, "argv", ["training_pipeline", *args])
    monkeypatch.delitem(sys.modules, "pipelines.training_pipeline", raising=False)
    runpy.run_module("pipelines.training_pipeline", run_name="__main__")
    return bool(calls)


@pytest.mark.parametrize("age,args,trains", [
    (5.0, ["--reason", "scheduled"], False),
    (5.0, ["--reason", "drift: data:aqi"], False),
    (5.0, ["--reason", "manual"], True),
    (5.0, [], True),
    (config.RETRAIN_COOLDOWN_HOURS + 1, ["--reason", "scheduled"], True),
    (config.RETRAIN_COOLDOWN_HOURS + 1, ["--reason", "drift: data:aqi"], True),
    (None, ["--reason", "scheduled"], True),
])
def test_scheduled_and_drift_training_share_one_cooldown(monkeypatch, age, args, trains):
    assert run_training_cli(monkeypatch, age, *args) is trains


def test_hours_since_training(monkeypatch):
    class S:
        frame = pd.DataFrame()

        def read(self, *a, **k):
            return self.frame
    s = S()
    monkeypatch.setattr(training, "get_store", lambda: s)
    assert training.hours_since_training() is None
    now = pd.Timestamp.now("UTC").tz_localize(None)
    s.frame = pd.DataFrame({"trained_at": [now - pd.Timedelta(hours=30), now - pd.Timedelta(hours=3)]})
    assert training.hours_since_training() == pytest.approx(3, abs=0.01)


def test_github_run_history_limits_drift_retraining(monkeypatch):
    monkeypatch.setattr(config, "GITHUB_TOKEN", "x")
    monkeypatch.setattr(config, "GITHUB_REPOSITORY", "o/r")
    seen = {}

    def reply(count):
        def get(url, params, **k):
            seen.update(params)
            return types.SimpleNamespace(raise_for_status=lambda: None, json=lambda: {"total_count": count})
        return get
    monkeypatch.setattr(notify.requests, "get", reply(1))
    assert notify.training_run_since(20) is True
    assert seen["created"].startswith(">=") and seen["created"].endswith("Z")
    monkeypatch.setattr(notify.requests, "get", reply(0))
    assert notify.training_run_since(20) is False

    def boom(*a, **k):
        raise ConnectionError
    monkeypatch.setattr(notify.requests, "get", boom)
    assert notify.training_run_since(20) is True  # unknown: do not start another


def test_drift_does_not_retrain_after_a_recent_run(monkeypatch):
    monkeypatch.setattr(drift_agent, "_recent_action", lambda *a: False)
    now = pd.Timestamp("2026-12-25 12:00")
    monkeypatch.setattr(notify, "training_run_since", lambda h: False)
    assert drift_agent._recent_retrain(now, "2026-12-24 12:00") is False
    assert drift_agent._recent_retrain(now, "2026-12-25 01:00") is True
    monkeypatch.setattr(notify, "training_run_since", lambda h: True)
    assert drift_agent._recent_retrain(now, "2026-12-24 12:00") is True


def test_a_lost_connection_is_not_a_missing_table(hw):
    def offline(name, version):
        raise ConnectionError("no route")
    hw.fs.get_feature_group = offline
    with pytest.raises(StoreReadError):
        hw.read(NAME)
    with pytest.raises(StoreReadError):
        hw.insert(NAME, rows("a"))
    assert not hw.fs.created
