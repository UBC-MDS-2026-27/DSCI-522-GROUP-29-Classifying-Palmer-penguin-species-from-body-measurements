"""Tests for the training-set summary table."""

import pandas as pd
import pytest

from src.training_summary import training_summary

FEATURES = [
    "bill_length_mm",
    "bill_depth_mm",
    "flipper_length_mm",
    "body_mass_g",
]
SPECIES_ORDER = ["Adelie", "Chinstrap", "Gentoo"]


def _row(species, bill_length, bill_depth, flipper, mass):
    return {
        "species": species,
        "bill_length_mm": bill_length,
        "bill_depth_mm": bill_depth,
        "flipper_length_mm": flipper,
        "body_mass_g": mass,
    }


def test_summary_keeps_species_order_when_rows_are_shuffled():
    """Two birds of each species, with Chinstrap rows placed first."""
    train = pd.DataFrame(
        [
            _row("Chinstrap", 50, 18, 196, 3700),
            _row("Chinstrap", 52, 18, 198, 3800),
            _row("Adelie", 40, 18, 190, 3700),
            _row("Adelie", 42, 19, 192, 3800),
            _row("Gentoo", 46, 15, 210, 5000),
            _row("Gentoo", 48, 15, 220, 5200),
        ]
    )

    summary = training_summary(train, FEATURES, SPECIES_ORDER)

    assert summary["Species"].tolist() == SPECIES_ORDER
    assert summary["Birds"].tolist() == [2, 2, 2]
    assert summary.loc[0, "Bill length (mm)"] == 41.0
    assert summary.loc[1, "Bill depth (mm)"] == 18.0
    assert summary.loc[2, "Body mass (g)"] == 5100.0


def test_summary_rounds_means_and_keeps_unequal_counts():
    """Three Adelie, one Chinstrap, and two Gentoo, with a rounded mean."""
    train = pd.DataFrame(
        [
            _row("Adelie", 10.0, 18.0, 190, 3000),
            _row("Adelie", 10.0, 18.0, 190, 3000),
            _row("Adelie", 10.2, 18.0, 190, 3000),
            _row("Gentoo", 47.0, 15.0, 210, 5000),
            _row("Gentoo", 48.0, 15.0, 220, 5200),
            _row("Chinstrap", 49.0, 18.4, 196, 3700),
        ]
    )

    summary = training_summary(train, FEATURES, SPECIES_ORDER)

    assert summary["Birds"].tolist() == [3, 1, 2]
    assert summary.loc[0, "Bill length (mm)"] == 10.1
    assert summary.loc[2, "Flipper length (mm)"] == 215.0


def test_single_bird_species_uses_that_birds_measurements():
    """A species with one bird keeps that bird's measurements as the mean."""
    train = pd.DataFrame(
        [
            _row("Adelie", 39.0, 18.0, 190, 3700),
            _row("Adelie", 41.0, 19.0, 192, 3800),
            _row("Chinstrap", 48.9, 18.4, 195.9, 3716.2),
            _row("Gentoo", 47.0, 15.0, 217, 5000),
            _row("Gentoo", 49.0, 15.0, 219, 5200),
        ]
    )

    summary = training_summary(train, FEATURES, SPECIES_ORDER)
    chinstrap = summary.loc[summary["Species"] == "Chinstrap"].iloc[0]

    assert chinstrap["Birds"] == 1
    assert chinstrap["Bill length (mm)"] == 48.9
    assert chinstrap["Bill depth (mm)"] == 18.4
    assert chinstrap["Flipper length (mm)"] == 195.9
    assert chinstrap["Body mass (g)"] == 3716.2


def test_missing_species_column_raises():
    """A table without species cannot be summarized."""
    train = pd.DataFrame(
        [
            _row("Adelie", 40, 18, 190, 3700),
            _row("Chinstrap", 50, 18, 196, 3700),
            _row("Gentoo", 46, 15, 210, 5000),
        ]
    ).drop(columns=["species"])

    with pytest.raises(ValueError, match="species"):
        training_summary(train, FEATURES, SPECIES_ORDER)
