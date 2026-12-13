"""Split a dataset by target class and remove rows with missing features."""

from sklearn.model_selection import train_test_split

def clean_and_split(df, features, target="species", test_size=0.25, seed=522):
    """Stratify-split rows into train/test sets and drop incomplete feature rows.

    Parameters
    ----------
    df : pandas.DataFrame
        Input table with target and feature columns.
    features : list of str
        Columns checked for missing values after splitting.
    target : str, default="species"
        Stratification target column name.
    test_size : float, default=0.25
        Fraction of rows assigned to the test split (between 0 and 1).
    seed : int, default=522
        Random seed for reproducible splitting.

    Returns
    -------
    tuple of (pandas.DataFrame, pandas.DataFrame)
        Cleaned ``(train_df, test_df)`` DataFrames.

    Raises
    ------
    ValueError
        If ``target`` or any column in ``features`` is missing, or if
        ``test_size`` is not strictly between 0 and 1.
    """
    if not 0 < test_size < 1:
        raise ValueError("test_size must be strictly between 0 and 1.")
    if target not in df.columns:
        raise ValueError(f"Missing target column: {target}")
    missing_cols = [col for col in features if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing feature column: {missing_cols[0]}")

    train_raw, test_raw = train_test_split(
        df,
        test_size=test_size,
        random_state=seed,
        stratify=df[target],
    )
    return (
        train_raw.dropna(subset=features).copy(),
        test_raw.dropna(subset=features).copy(),
    )