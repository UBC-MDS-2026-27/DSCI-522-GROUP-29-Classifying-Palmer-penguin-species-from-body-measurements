"""Cleans the raw Palmer penguins dataset and splits it into train and test sets."""
import os
from pathlib import Path
import click
import pandas as pd
from sklearn.model_selection import train_test_split

FEATURES = [
    "bill_length_mm",
    "bill_depth_mm",
    "flipper_length_mm",
    "body_mass_g",
]
TARGET = "species"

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
    os.makedirs(data_to, exist_ok=True)

    penguins = pd.read_csv(raw_data)

    # TODO: Raw data validation happens here

    train_df, test_df = train_test_split(
        penguins,
        test_size=0.25,
        random_state=seed,
        stratify=penguins[TARGET],
    )

    train_fit = train_df.dropna(subset=FEATURES).copy()
    test_fit = test_df.dropna(subset=FEATURES).copy()

    # TODO: Training data validation happens here
    
    processed_dir = Path(data_to)
    train_fit.to_csv(processed_dir / "penguins_train.csv", index=False)
    test_fit.to_csv(processed_dir / "penguins_test.csv", index=False)


if __name__ == "__main__":
    main()
