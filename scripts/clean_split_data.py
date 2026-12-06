"""Cleans the raw Palmer penguins dataset and splits it into train and test sets."""

import os
from pathlib import Path

import click
import pandas as pd
import pointblank as pb
from sklearn.model_selection import train_test_split

FEATURES = [
    "bill_length_mm",
    "bill_depth_mm",
    "flipper_length_mm",
    "body_mass_g",
]
TARGET = "species"
EXPECTED_SPECIES = ["Adelie", "Chinstrap", "Gentoo"]
# Fixed before the split. Real measurements fall inside these bounds.
MEASUREMENT_RANGES = {
    "bill_length_mm": (30, 70),
    "bill_depth_mm": (10, 25),
    "flipper_length_mm": (150, 250),
    "body_mass_g": (2000, 7000),
}
# Two of 344 birds are missing the four measurements. More than 5% stops the script.
MISSING_ERROR_PROPORTION = 0.05
MIN_CLASS_SHARE = 0.10
MAX_ABS_CORRELATION = 0.90


def _require_csv(raw_data):
    """Stop when the input is not a CSV file."""
    if not str(raw_data).lower().endswith(".csv"):
        raise ValueError(f"Expected a CSV file, got: {raw_data}")


def _column_types_ok(penguins):
    """species is text and the four measurements are floating-point numbers."""
    expected = {
        TARGET: "str",
        "bill_length_mm": "float64",
        "bill_depth_mm": "float64",
        "flipper_length_mm": "float64",
        "body_mass_g": "float64",
    }
    actual = {column: str(penguins[column].dtype) for column in expected}
    return [actual == expected]


def _validate_raw(penguins):
    """Check the raw table before any split. Missingness may be below 5%."""
    (
        pb.Validate(data=penguins)
        .col_exists(columns=[TARGET, *FEATURES])
        .specially(
            expr=_column_types_ok,
            brief="species is text and the four measurements are floats.",
        )
        .col_vals_in_set(columns=TARGET, set=EXPECTED_SPECIES)
        .col_vals_between(
            columns="bill_length_mm",
            left=MEASUREMENT_RANGES["bill_length_mm"][0],
            right=MEASUREMENT_RANGES["bill_length_mm"][1],
            na_pass=True,
        )
        .col_vals_between(
            columns="bill_depth_mm",
            left=MEASUREMENT_RANGES["bill_depth_mm"][0],
            right=MEASUREMENT_RANGES["bill_depth_mm"][1],
            na_pass=True,
        )
        .col_vals_between(
            columns="flipper_length_mm",
            left=MEASUREMENT_RANGES["flipper_length_mm"][0],
            right=MEASUREMENT_RANGES["flipper_length_mm"][1],
            na_pass=True,
        )
        .col_vals_between(
            columns="body_mass_g",
            left=MEASUREMENT_RANGES["body_mass_g"][0],
            right=MEASUREMENT_RANGES["body_mass_g"][1],
            na_pass=True,
        )
        .rows_distinct()
        .specially(
            expr=lambda data: [not bool(data.isna().all(axis=1).any())],
            brief="No row is entirely empty.",
        )
        .interrogate()
        .assert_passing()
    )
    (
        pb.Validate(data=penguins)
        .col_vals_not_null(
            columns=FEATURES,
            thresholds=pb.Thresholds(error=MISSING_ERROR_PROPORTION),
        )
        .interrogate()
        .assert_below_threshold(level="error")
    )


def _class_shares_ok(train_fit):
    """Each expected species is present and is at least 10% of training rows."""
    shares = train_fit[TARGET].value_counts(normalize=True)
    has_all_species = set(shares.index) == set(EXPECTED_SPECIES)
    return [bool(has_all_species and float(shares.min()) >= MIN_CLASS_SHARE)]


def _target_correlation_ok(train_fit):
    """Species-feature correlations stay below 0.90. Training rows only."""
    codes = train_fit[TARGET].map(
        {name: index for index, name in enumerate(EXPECTED_SPECIES)}
    )
    strongest = train_fit[FEATURES].corrwith(codes).abs().max()
    return [bool(strongest < MAX_ABS_CORRELATION)]


def _feature_correlation_ok(train_fit):
    """Feature-feature correlations stay below 0.90. Training rows only."""
    correlation = train_fit[FEATURES].corr().abs()
    strongest = 0.0
    for left_index, left in enumerate(FEATURES):
        for right in FEATURES[left_index + 1 :]:
            strongest = max(strongest, float(correlation.loc[left, right]))
    return [bool(strongest < MAX_ABS_CORRELATION)]


def _validate_training(train_fit):
    """Check class balance and correlations after the split, on training rows only."""
    (
        pb.Validate(data=train_fit)
        .specially(
            expr=_class_shares_ok,
            brief="Each species is at least 10% of the training rows.",
        )
        .specially(
            expr=_target_correlation_ok,
            brief="No species-feature correlation reaches 0.90.",
        )
        .specially(
            expr=_feature_correlation_ok,
            brief="No feature-feature correlation reaches 0.90.",
        )
        .interrogate()
        .assert_passing()
    )


@click.command()
@click.option(
    "--raw-data",
    type=str,
    required=True,
    help="Path to the raw penguins CSV file.",
)
@click.option(
    "--data-to",
    type=str,
    required=True,
    help="Directory path where processed train and test CSVs will be saved.",
)
@click.option(
    "--seed",
    type=int,
    default=522,
    help="Random seed for reproducible train/test split.",
)
def main(raw_data, data_to, seed):
    """Clean raw data, split into train and test sets, and save to disk."""
    _require_csv(raw_data)
    os.makedirs(data_to, exist_ok=True)

    penguins = pd.read_csv(raw_data)
    _validate_raw(penguins)

    train_df, test_df = train_test_split(
        penguins,
        test_size=0.25,
        random_state=seed,
        stratify=penguins[TARGET],
    )

    train_fit = train_df.dropna(subset=FEATURES).copy()
    test_fit = test_df.dropna(subset=FEATURES).copy()
    _validate_training(train_fit)

    processed_dir = Path(data_to)
    train_fit.to_csv(processed_dir / "penguins_train.csv", index=False)
    test_fit.to_csv(processed_dir / "penguins_test.csv", index=False)


if __name__ == "__main__":
    main()
