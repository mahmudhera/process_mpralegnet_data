#!/usr/bin/env python3
"""
Aggregate repeated log2 records by name and write a two-column TSV: name, log2.

Default behavior is strict: every name must have exactly --expected-count records.
Use --on-bad-count drop to skip incomplete/overrepresented names, or keep to
aggregate them anyway while reporting them to stderr.
"""

import argparse
import csv
import math
import statistics
import sys
from collections import defaultdict


def parse_args():
    parser = argparse.ArgumentParser(
        description="Aggregate repeated log2 values by name into a two-column TSV."
    )
    parser.add_argument("-i", "--input", required=True, help="Input TSV file.")
    parser.add_argument("-o", "--output", required=True, help="Output TSV file.")
    parser.add_argument("--name-col", default="name", help="Name/id column. Default: name")
    parser.add_argument("--value-col", default="log2", help="Numeric value column. Default: log2")
    parser.add_argument(
        "--expected-count",
        type=int,
        default=3,
        help="Expected number of records per name. Default: 3",
    )
    parser.add_argument(
        "--agg",
        choices=("mean", "median", "sum"),
        default="mean",
        help="Aggregation method for log2 values. Default: mean",
    )
    parser.add_argument(
        "--on-bad-count",
        choices=("error", "drop", "keep"),
        default="error",
        help=(
            "What to do when a name does not have --expected-count records: "
            "error = stop, drop = skip, keep = aggregate anyway. Default: error"
        ),
    )
    parser.add_argument(
        "--na-values",
        default="NA,N/A,NaN,nan,NULL,null,",
        help="Comma-separated values treated as missing. Default includes empty string.",
    )
    parser.add_argument(
        "--float-format",
        default=".12g",
        help="Python format specifier for output log2 values. Default: .12g",
    )
    return parser.parse_args()


def fail(message, exit_code=1):
    print(f"ERROR: {message}", file=sys.stderr)
    sys.exit(exit_code)


def aggregate(values, method):
    if method == "mean":
        return statistics.fmean(values)
    if method == "median":
        return statistics.median(values)
    if method == "sum":
        return sum(values)
    raise ValueError(f"Unknown aggregation method: {method}")


def main():
    args = parse_args()

    if args.expected_count <= 0:
        fail("--expected-count must be a positive integer")

    na_values = set(args.na_values.split(","))
    grouped = defaultdict(list)
    row_count = 0

    try:
        infile = open(args.input, "r", newline="")
    except OSError as e:
        fail(f"Could not open input file '{args.input}': {e}")

    with infile:
        reader = csv.DictReader(infile, delimiter="\t")
        if reader.fieldnames is None:
            fail("Input file is empty or has no header")

        missing_cols = [c for c in (args.name_col, args.value_col) if c not in reader.fieldnames]
        if missing_cols:
            fail(
                "Missing required column(s): "
                + ", ".join(missing_cols)
                + f". Available columns: {', '.join(reader.fieldnames)}"
            )

        for line_number, row in enumerate(reader, start=2):
            row_count += 1
            name = row.get(args.name_col, "")
            raw_value = row.get(args.value_col, "")

            if name in na_values:
                fail(f"Missing name at line {line_number}")
            if raw_value in na_values:
                fail(f"Missing {args.value_col} value for name '{name}' at line {line_number}")

            try:
                value = float(raw_value)
            except ValueError:
                fail(
                    f"Non-numeric {args.value_col} value '{raw_value}' "
                    f"for name '{name}' at line {line_number}"
                )
            if not math.isfinite(value):
                fail(
                    f"Non-finite {args.value_col} value '{raw_value}' "
                    f"for name '{name}' at line {line_number}"
                )

            grouped[name].append(value)

    if row_count == 0:
        fail("Input file has a header but no data rows")

    bad_counts = {name: len(values) for name, values in grouped.items() if len(values) != args.expected_count}
    if bad_counts:
        examples = ", ".join(
            f"{name}={count}" for name, count in list(sorted(bad_counts.items()))[:10]
        )
        message = (
            f"{len(bad_counts)} name(s) do not have exactly {args.expected_count} records. "
            f"Examples: {examples}"
        )
        if args.on_bad_count == "error":
            fail(message + "; use --on-bad-count drop or keep to continue")
        print("WARNING: " + message, file=sys.stderr)

    try:
        outfile = open(args.output, "w", newline="")
    except OSError as e:
        fail(f"Could not open output file '{args.output}': {e}")

    kept = 0
    dropped = 0
    with outfile:
        writer = csv.writer(outfile, delimiter="\t", lineterminator="\n")
        writer.writerow([args.name_col, args.value_col])
        for name in sorted(grouped):
            values = grouped[name]
            if len(values) != args.expected_count and args.on_bad_count == "drop":
                dropped += 1
                continue
            out_value = aggregate(values, args.agg)
            writer.writerow([name, format(out_value, args.float_format)])
            kept += 1

    print(
        f"Wrote {kept} aggregated record(s) to {args.output}; "
        f"dropped {dropped} name(s).",
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()
