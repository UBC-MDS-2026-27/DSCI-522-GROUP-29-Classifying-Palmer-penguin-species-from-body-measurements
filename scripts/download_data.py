"""Downloads the raw Palmer penguins dataset and saves it as a CSV file."""

import os
import click
import pandas as pd

@click.command()
@click.option(
    "--url",
    type=str,
    required=True,
    help="URL of the raw dataset to download.",
)
@click.option(
    "--write-to",
    type=str,
    required=True,
    help="Path (including filename) where the raw CSV will be saved.",
)
def main(url, write_to):
    """Download data from the given URL and write it to disk."""
    if os.path.dirname(write_to):
        os.makedirs(os.path.dirname(write_to), exist_ok=True)
    
    pd.read_csv(url).to_csv(write_to, index=False)


if __name__ == "__main__":
    main()
