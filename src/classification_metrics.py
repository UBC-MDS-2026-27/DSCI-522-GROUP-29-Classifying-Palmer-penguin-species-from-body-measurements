"""Summarize classification predictions without fitting a model."""


import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score


def classification_metrics(observed, predicted):
    """Compute accuracy and macro-F1 from paired species labels.

    Parameters
    ----------
    observed, predicted : one-dimensional array-like of str
        Nonempty sequences of nonmissing species labels with equal lengths.
        Pairing is positional, regardless of pandas index labels. Macro-F1
        averages over the union of observed and predicted classes, using zero
        for a class with no true positives.

    Returns
    -------
    pandas.DataFrame
        Two rows labelled Accuracy and Macro-F1, with columns Metric and Value.
        Values are unrounded so callers control output precision.

    Raises
    ------
    ValueError
        If labels are empty, missing, non-string, multidimensional, or unequal
        in length.
    """
    observed = np.asarray(observed, dtype=object)
    predicted = np.asarray(predicted, dtype=object)
    if observed.ndim != 1 or predicted.ndim != 1:
        raise ValueError("Observed and predicted labels must be one-dimensional.")
    if len(observed) == 0 or len(observed) != len(predicted):
        raise ValueError("Labels must be nonempty and have equal lengths.")
    for labels in (observed, predicted):
        if any(not isinstance(label, str) or not label.strip() for label in labels):
            raise ValueError("Labels must be nonmissing, nonempty strings.")

    return pd.DataFrame({
        "Metric": ["Accuracy", "Macro-F1"],
        "Value": [
            accuracy_score(observed, predicted),
            f1_score(observed, predicted, average="macro", zero_division=0),
        ],
    })
