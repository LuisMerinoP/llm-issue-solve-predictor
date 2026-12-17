"""Stage `merge`: stack both raw files into one table, tagging each row with its source file."""
import sys
from pathlib import Path

import pandas as pd

RAW_DIR = Path("data/raw")
OUT = Path("data/interim/10_merged.csv")


def main():
    df1 = pd.read_csv(RAW_DIR / "swebench_lite_runs_I.csv")
    df2 = pd.read_csv(RAW_DIR / "swebench_lite_runs_II.csv")
    # Tag each row with its file; concat aligns columns by name, so the different order in file II is fine
    df = pd.concat([df1.assign(source="I"), df2.assign(source="II")], ignore_index=True)

    assert len(df) == len(df1) + len(df2)
    assert set(df1.columns) == set(df2.columns)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"merge: {len(df1)} + {len(df2)} = {len(df)} rows -> {OUT}", file=sys.stderr)


if __name__ == "__main__":
    main()
