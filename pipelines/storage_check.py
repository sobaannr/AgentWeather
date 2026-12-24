"""Check that saving to Hopsworks works and starts no job on its cluster.

Uses the real storage code on a small throwaway table, which is deleted at the end.
Usage: python -m pipelines.storage_check   (Linux only, see .github/workflows/storage_check.yml)
"""
import sys

import pandas as pd

from pipelines._common import setup_logging

setup_logging()

from agentweather.store import DIRECT_VERSION, FEATURE_GROUPS, FG, StoreReadError, get_store  # noqa: E402

NAME = "storage_check"


def main() -> int:
    FEATURE_GROUPS[NAME] = FG(("id",), "timestamp", "Temporary table of pipelines/storage_check.py")
    store = get_store()
    if store.backend != "hopsworks":
        print("FAIL: not connected to Hopsworks")
        return 1
    if not store._can_write_direct():
        print("FAIL: the deltalake package is missing, so saves would start cluster jobs")
        return 1

    def table(ids, value):
        return pd.DataFrame({"id": ids, "timestamp": pd.Timestamp("2026-01-01"), "value": value, "note": "check"})

    ok = True
    try:
        store.insert(NAME, table(["a", "b"], 1.0))
        store.insert(NAME, table(["b", "c"], 2.0))
        print("PASS: create and update")
        try:
            got = store.read(NAME, strict=True).set_index("id")["value"].to_dict()
            ok = got == {"a": 1.0, "b": 2.0, "c": 2.0}
            print("PASS: read" if ok else f"FAIL: read returned {got}")
        except StoreReadError as e:
            ok = False
            print(f"FAIL: read: {str(e)[:300]}")
        jobs = [j for j in store.project.get_job_api().get_jobs() if j.name.startswith(NAME)]
        runs = sum(len(j.get_executions() or []) for j in jobs)
        print(f"{'PASS' if runs == 0 else 'FAIL'}: {runs} cluster job runs")
        ok = ok and runs == 0
    except Exception as e:  # noqa: BLE001
        ok = False
        print(f"FAIL: save: {type(e).__name__}: {str(e)[:600]}")
    finally:
        left = store._lookup(NAME, DIRECT_VERSION)
        if left is not None:
            left.delete()
            print("Temporary table deleted")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
