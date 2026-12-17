"""Stage `drop_constant_columns`: remove the columns listed in params.yaml after checking they are constant.

A listed column must hold at most one distinct value (empty cells ignored); otherwise the stage fails,
so a future data version that varies e.g. the model is not silently stripped of that information.
"""
import sys
from pathlib import Path

import pandas as pd
import yaml

IN = Path("data/interim/50_elapsed_flagged.csv")
OUT = Path("data/interim/60_constants_dropped.csv")


def main():
    columns = yaml.safe_load(open("params.yaml"))["drop_constant_columns"]["columns"]

    df = pd.read_csv(IN)

    missing = [c for c in columns if c not in df.columns]
    assert not missing, f"listed columns not in the data: {missing}"
    varying = [c for c in columns if df[c].nunique() > 1]
    assert not varying, f"listed columns are not constant: {varying}"

    df = df.drop(columns=list(columns))

    df.to_csv(OUT, index=False)
    print(f"drop_constant_columns: dropped {len(columns)} columns, {df.shape[1]} left -> {OUT}", file=sys.stderr)


if __name__ == "__main__":
    main()
