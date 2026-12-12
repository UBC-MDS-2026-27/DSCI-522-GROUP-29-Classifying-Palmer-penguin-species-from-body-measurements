"""Summarize the training penguins by species."""

FEATURE_LABELS = {
    "bill_length_mm": "Bill length (mm)",
    "bill_depth_mm": "Bill depth (mm)",
    "flipper_length_mm": "Flipper length (mm)",
    "body_mass_g": "Body mass (g)",
}


def training_summary(train, features, species_order):
    """Count the birds of each species and average their measurements.

    Parameters
    ----------
    train : pandas.DataFrame
        Cleaned training rows. Must contain a ``species`` column and every
        column named in ``features``.
    features : list of str
        Measurement columns, in the order they should appear in the result.
    species_order : list of str
        Species names. Every name must occur at least once. The result uses
        this order.

    Returns
    -------
    pandas.DataFrame
        One row per species. The columns are ``Species``, ``Birds``, and one
        column per measurement. Counts are integers. Means are rounded to one
        decimal place.

    Raises
    ------
    ValueError
        If ``species`` or a measurement column is missing, or if a species in
        ``species_order`` has no rows.
    """
    if "species" not in train.columns:
        raise ValueError("Missing required column: species")

    missing = [column for column in features if column not in train.columns]
    if missing:
        raise ValueError(f"Missing required column: {missing[0]}")

    unknown = [column for column in features if column not in FEATURE_LABELS]
    if unknown:
        raise ValueError(f"Unknown measurement column: {unknown[0]}")

    present = set(train["species"].dropna().unique())
    absent = [name for name in species_order if name not in present]
    if absent:
        raise ValueError(f"No rows for species: {absent[0]}")

    counts = train["species"].value_counts().reindex(species_order)
    means = (
        train.groupby("species", observed=True)[list(features)]
        .mean()
        .reindex(species_order)
    )
    summary = means.round(1)
    summary.insert(0, "Birds", counts.astype(int).to_list())
    summary = summary.reset_index()
    summary = summary.rename(
        columns={
            "species": "Species",
            **{column: FEATURE_LABELS[column] for column in features},
        }
    )
    return summary
