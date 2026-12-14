"""Label coefficients from a fitted multiclass linear classifier."""


import numpy as np
import pandas as pd


def coefficient_table(model, features):
    """Return feature-by-class coefficients in the estimator's class order.

    Parameters
    ----------
    model : fitted multiclass estimator
        Must expose finite numeric coef_ of shape (classes, features) and
        classes_ containing at least three unique string labels. For the
        project's logistic regression pipeline these coefficients use the
        measurements standardized by its fitted scaler.
    features : sequence of str
        Nonempty, unique feature names in the order supplied during fitting.

    Returns
    -------
    pandas.DataFrame
        Features as rows with index name Measurement, and classes as columns.
        Values retain their original precision.

    Raises
    ------
    ValueError
        If the estimator is unfitted, binary, or has incompatible or nonfinite
        coefficients, or the feature/class names are invalid.
    """
    if isinstance(features, str):
        raise ValueError("Features must be a sequence of unique names.")
    try:
        features = list(features)
    except TypeError as exc:
        raise ValueError("Features must be a sequence of unique names.") from exc
    if (not features or any(not isinstance(name, str) or not name.strip()
                            for name in features)
            or len(set(features)) != len(features)):
        raise ValueError("Features must be nonempty, unique string names.")
    if not hasattr(model, "coef_") or not hasattr(model, "classes_"):
        raise ValueError("Model must be fitted and expose coef_ and classes_.")
    classes = np.asarray(model.classes_, dtype=object)
    if (classes.ndim != 1 or len(classes) < 3
            or any(not isinstance(name, str) or not name.strip() for name in classes)
            or len(set(classes)) != len(classes)):
        raise ValueError("Model must have at least three unique string class labels.")
    try:
        values = np.asarray(model.coef_, dtype=float)
    except (ValueError, TypeError) as exc:
        raise ValueError("Coefficients must be finite numeric values.") from exc
    if values.shape != (len(classes), len(features)):
        raise ValueError("Coefficient shape must match the class and feature counts.")
    if not np.isfinite(values).all():
        raise ValueError("Coefficients must be finite numeric values.")
    return pd.DataFrame(
        values.T,
        index=pd.Index(features, name="Measurement"),
        columns=classes,
    )
