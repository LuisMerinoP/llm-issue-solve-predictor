"""Stage `flag_evaluated`: mark the runs the SWE-bench harness evaluated (`resolved` not empty).

Unevaluated runs keep their row (their run data is still valid) but have an unknown outcome,
so analyses that need the result filter on `evaluated` instead of treating them as failures.
"""
import sys
from pathlib import Path

import pandas as pd

IN = Path("data/interim/30_notes_extracted.csv")
OUT = Path("data/interim/40_evaluated_flagged.csv")


def main():
    df = pd.read_csv(IN)

    df["evaluated"] = df["resolved"].notna()

    # The other harness columns must be empty exactly when resolved is empty
    assert (df["resolution_status"].notna() == df["evaluated"]).all()

    df.to_csv(OUT, index=False)
    n_eval = int(df["evaluated"].sum())
    print(f"flag_evaluated: {len(df)} rows, {n_eval} evaluated, {len(df) - n_eval} not evaluated -> {OUT}",
          file=sys.stderr)


if __name__ == "__main__":
    main()
