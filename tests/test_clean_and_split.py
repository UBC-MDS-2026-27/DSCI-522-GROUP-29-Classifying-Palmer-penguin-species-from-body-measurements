"""Tests for the clean_and_split function"""

import pandas as pd
import pytest

from src.clean_and_split import clean_and_split

FEATURES = [
    "bill_length_mm",
    "bill_depth_mm"
]

SPECIES = ["Adelie", "Chinstrap"]

def _sample_df():
    return pd.DataFrame(
        {
            "species": ["Adelie"] * 4 + ["Chinstrap"] * 4,
            "bill_length_mm": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0],
            "bill_depth_mm": [10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0, 80.0],
        }
    )

def test_stratified_split_proportions():
    """Normal case: preserves class balance and split sizes."""
    train, test = clean_and_split(_sample_df(), FEATURES, test_size=0.25, seed=10)
    assert len(train) == 6
    assert len(test) == 2
    assert train["species"].value_counts().to_dict() == {"Adelie": 3, "Chinstrap": 3}
    assert test["species"].value_counts().to_dict() == {"Adelie": 1, "Chinstrap": 1}
    
def test_reproducible_with_same_seed():
    """Normal case: identical seed returns identical splits."""
    train_1, test_1 = clean_and_split(_sample_df(), FEATURES, test_size=0.25, seed=99)
    train_2, test_2 = clean_and_split(_sample_df(), FEATURES, test_size=0.25, seed=99)
    pd.testing.assert_frame_equal(train_1, train_2)
    pd.testing.assert_frame_equal(test_1, test_2)
    
def test_drops_missing_feature_but_keeps_missing_extra_col():
    """Edge case: drops NA in features, keeps NA in unused columns."""
    df = _sample_df()
    df["extra"] = ["x", None, "x", "x", "x", "x", "x", "x"]
    df.loc[0, "bill_length_mm"] = None
    train, test = clean_and_split(df, FEATURES, test_size=0.25, seed=10)
    combined = pd.concat([train, test])
    assert len(combined) == 7
    assert combined["extra"].isna().sum() == 1
    
def test_invalid_inputs_raise_value_error():
    """Error case: invalid test_size or missing column raises ValueError."""
    df = _sample_df()
    with pytest.raises(ValueError):
        clean_and_split(df, FEATURES, test_size=1.5)
    with pytest.raises(ValueError):
        clean_and_split(df, ["missing_col"])