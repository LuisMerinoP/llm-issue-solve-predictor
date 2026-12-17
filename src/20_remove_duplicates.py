"""Stage `remove_duplicates`: drop the records listed in params.yaml and check no duplicate runs remain."""
import sys
from pathlib import Path

import pandas as pd
import yaml

IN = Path("data/interim/10_merged.csv")
OUT = Path("data/interim/20_deduplicated.csv")


def main():
    exclusions = yaml.safe_load(open("params.yaml"))["remove_duplicates"]["exclusions"]
    excl = pd.DataFrame(exclusions)[["experiment_id", "source"]]

    df = pd.read_csv(IN)
    n_in = len(df)

    # Anti-join: keep the rows that do not match any (experiment_id, source) in the exclusions
    df = (df.merge(excl, how="left", on=["experiment_id", "source"], indicator=True)
            .query('_merge == "left_only"')
            .drop(columns="_merge")
            .reset_index(drop=True))

    assert len(df) == n_in - len(excl), "an exclusion did not match exactly one row"
    assert not df["experiment_id"].duplicated().any()
    assert not df.duplicated(subset=["instance_id", "mode", "run_number"]).any()

    df.to_csv(OUT, index=False)
    print(f"remove_duplicates: {n_in} rows - {len(excl)} excluded = {len(df)} rows -> {OUT}", file=sys.stderr)


if __name__ == "__main__":
    main()
