"""Stage `flag_elapsed_outliers`: mark runs whose wall-clock time is dominated by waiting, not agent work.

elapsed_seconds is kept unchanged (it is correct as clock time); the flag lets analyses exclude,
cap or transform it. The ratio is computed here only to apply the rule and is not stored.
"""
import sys
from pathlib import Path

import pandas as pd
import yaml

IN = Path("data/interim/40_evaluated_flagged.csv")
OUT = Path("data/interim/50_elapsed_flagged.csv")


def main():
    max_sec_per_step = yaml.safe_load(open("params.yaml"))["flag_elapsed_outliers"]["max_sec_per_step"]

    df = pd.read_csv(IN)
    assert (df["steps_used"] > 0).all()

    sec_per_step = df["elapsed_seconds"] / df["steps_used"]
    df["elapsed_outlier"] = sec_per_step > max_sec_per_step

    df.to_csv(OUT, index=False)
    print(f"flag_elapsed_outliers: {int(df['elapsed_outlier'].sum())} of {len(df)} runs over "
          f"{max_sec_per_step} s/step -> {OUT}", file=sys.stderr)


if __name__ == "__main__":
    main()
