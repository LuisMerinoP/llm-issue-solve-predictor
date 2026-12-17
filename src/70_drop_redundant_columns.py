"""Stage `drop_redundant_columns`: remove the columns listed in params.yaml after checking they are redundant.

Each listed column has a check below that recomputes it from the columns that are kept. If a check fails
(the relationship no longer holds), the stage fails instead of dropping a column that carries information.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

IN = Path("data/interim/60_constants_dropped.csv")
OUT = Path("data/interim/70_redundant_dropped.csv")


def ratio_matches(stored, num, den, atol):
    """stored == num / den, ignoring rows where the ratio is undefined (0/0) or not recorded."""
    defined = (den > 0) & stored.notna()
    return np.isclose(stored[defined], num[defined] / den[defined], atol=atol).all()


CHECKS = {
    "llm_calls":        lambda d: (d["llm_calls"] == d["steps_used"]).all(),
    "problem_category": lambda d: (d["problem_category"] == d["repository"]).all(),
    "timestamp":        lambda d: np.allclose(
        (pd.to_datetime(d["timestamp"]) - pd.to_datetime(d["start_time"], unit="s")).dt.total_seconds(),
        7200, atol=1),
    "step_limit_ratio": lambda d: np.isclose(d["step_limit_ratio"], d["steps_used"] / 100, atol=1e-3).all(),
    "cost_per_step":    lambda d: ratio_matches(d["cost_per_step"], d["total_cost_usd"], d["steps_used"], 1e-4),
    "end_time":         lambda d: np.isclose(d["end_time"], d["start_time"] + d["elapsed_seconds"], atol=0.05).all(),
    "total_tokens":     lambda d: (d["total_tokens"] == d["input_tokens"] + d["output_tokens"]).all(),
    "cache_hit_ratio":  lambda d: ratio_matches(d["cache_hit_ratio"], d["cached_input_tokens"], d["input_tokens"], 1e-3),
    "f2p_rate":         lambda d: ratio_matches(d["f2p_rate"], d["f2p_passed"], d["f2p_total"], 1e-3),
    "p2p_rate":         lambda d: ratio_matches(d["p2p_rate"], d["p2p_passed"], d["p2p_total"], 1e-3),
    "success":          lambda d: (d["success"] == d["resolved"].fillna(False).astype(bool)).all(),
}


def main():
    columns = yaml.safe_load(open("params.yaml"))["drop_redundant_columns"]["columns"]

    df = pd.read_csv(IN)

    unchecked = [c for c in columns if c not in CHECKS]
    assert not unchecked, f"no redundancy check defined for: {unchecked}"
    failed = [c for c in columns if not CHECKS[c](df)]
    assert not failed, f"columns are no longer redundant: {failed}"

    df = df.drop(columns=list(columns))

    df.to_csv(OUT, index=False)
    print(f"drop_redundant_columns: dropped {len(columns)} columns, {df.shape[1]} left -> {OUT}", file=sys.stderr)


if __name__ == "__main__":
    main()
