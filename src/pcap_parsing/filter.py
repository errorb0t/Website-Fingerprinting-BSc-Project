import argparse
from pathlib import Path

import numpy as np
import pandas as pd

DATA_WORKSPACE = Path("data")
parser = argparse.ArgumentParser(description="Filter a packet-feature dataset.")
parser.add_argument(
    "-i", "--input", type=Path, default=DATA_WORKSPACE / "unfiltered.csv",
    help="input CSV (default: %(default)s)",
)
parser.add_argument(
    "-o", "--output", type=Path, default=DATA_WORKSPACE / "filtered.csv",
    help="output CSV (default: %(default)s)",
)
args = parser.parse_args()

LEN_OUTLIER_THRESHOLD = 64000.0
ALMOST_EMPTY_ZERO_FRACTION = 0.95
READ_CHUNK_SIZE = 1000
MIN_VALID_SAMPLES_PER_WEBSITE = 500
# Dataset labels identified as duplicates during manual inspection.
DUPLICATE_WEBSITE_LABELS = {
    "be8b09f7f1f66235a9c91986952483f0": "twitter.com",
    "4c2bdce2bdddda832fa9e0e54191c91e": "youtu.be",
    "6ee83241f8ed74eff9a2ca6393fb5287": "goo.gl",
}

filtered_chunks = []
label_counts = pd.Series(dtype="int64")
len_cols = None
almost_empty_max_nonzero = None
total_rows = 0
almost_empty_rows = 0
len_outlier_rows = 0
dropped_rows = 0

# Build dataset
for chunk in pd.read_csv(args.input, chunksize=READ_CHUNK_SIZE):
    if len_cols is None:
        len_cols = [col for col in chunk.columns if col.startswith("len")]
        if not len_cols:
            raise ValueError("No len* columns found in dataset")
        almost_empty_max_nonzero = int(
            np.floor((1.0 - ALMOST_EMPTY_ZERO_FRACTION) * len(len_cols))
        )

    total_rows += len(chunk)

    len_values = chunk[len_cols].apply(pd.to_numeric, errors="coerce")
    chunk.loc[:, len_cols] = len_values

    nonzero_len_count = len_values.fillna(0).ne(0).sum(axis=1)
    almost_empty_mask = nonzero_len_count <= almost_empty_max_nonzero
    len_outlier_mask = len_values.abs().gt(LEN_OUTLIER_THRESHOLD).any(axis=1)
    rows_to_drop_mask = almost_empty_mask | len_outlier_mask

    almost_empty_rows += int(almost_empty_mask.sum())
    len_outlier_rows += int(len_outlier_mask.sum())
    dropped_rows += int(rows_to_drop_mask.sum())

    chunk = chunk.loc[~rows_to_drop_mask]
    if chunk.empty:
        continue

    label_counts = label_counts.add(chunk["label"].value_counts(), fill_value=0)
    filtered_chunks.append(chunk)

if not filtered_chunks:
    raise ValueError("No rows remaining after filtering")
dataset = pd.concat(filtered_chunks, ignore_index=True)

label_counts = label_counts.astype("int64").sort_values(ascending=False)
print(
    "Filtering rows",
    {
        "total_rows": int(total_rows),
        "almost_empty_rows": int(almost_empty_rows),
        "len_outlier_rows": int(len_outlier_rows),
        "dropped_rows": int(dropped_rows),
        "remaining_rows": int(len(dataset)),
        "almost_empty_max_nonzero_len_cells": almost_empty_max_nonzero,
        "len_outlier_threshold_abs": LEN_OUTLIER_THRESHOLD,
        "chunk_size": READ_CHUNK_SIZE,
    },
)

# Filter websites with too few valid samples plus known duplicate labels.
low_sample_labels = set(
    label_counts[label_counts < MIN_VALID_SAMPLES_PER_WEBSITE].index.tolist()
)
duplicate_labels = set(DUPLICATE_WEBSITE_LABELS.keys())
filtered_labels = low_sample_labels | duplicate_labels

dataset = dataset[~dataset["label"].isin(filtered_labels)]

print(
    "Filtering websites",
    {
        "min_valid_samples_per_website": MIN_VALID_SAMPLES_PER_WEBSITE,
        "removed_low_sample_websites": len(low_sample_labels),
        "removed_duplicate_websites": len(duplicate_labels),
        "removed_total_websites": len(filtered_labels),
        "remaining_websites": int(dataset["label"].nunique()),
        "removed_duplicate_domains": sorted(DUPLICATE_WEBSITE_LABELS.values()),
    },
)

# Write to filtered
dataset.to_csv(args.output, index=False)
