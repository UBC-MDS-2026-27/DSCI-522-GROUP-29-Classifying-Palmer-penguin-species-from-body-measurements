"""Confidence intervals for classification accuracy."""


from math import isfinite, sqrt
from numbers import Integral, Real
from statistics import NormalDist


def accuracy_interval(n_correct, n_total, confidence=0.95):
    """Calculate a Wilson score interval for a proportion of correct predictions.

    Parameters
    ----------
    n_correct : int
        Number of correct predictions, between zero and n_total inclusive.
    n_total : int
        Positive number of predictions. Observations are assumed independent
        with a common probability of correct classification.
    confidence : float, default 0.95
        Confidence level strictly between zero and one.

    Returns
    -------
    tuple of float
        Lower and upper bounds, restricted to [0, 1].

    Raises
    ------
    ValueError
        If counts are not integers, counts are invalid, or confidence is not
        finite and strictly between zero and one. Boolean inputs are invalid.
    """
    if any(isinstance(value, bool) or not isinstance(value, Integral)
           for value in (n_correct, n_total)):
        raise ValueError("Prediction counts must be integers, not booleans.")
    if n_total <= 0 or not 0 <= n_correct <= n_total:
        raise ValueError("Require n_total > 0 and 0 <= n_correct <= n_total.")
    if (isinstance(confidence, bool) or not isinstance(confidence, Real)
            or not isfinite(confidence) or not 0 < confidence < 1):
        raise ValueError("Confidence must be a finite number between zero and one.")

    # A lower-tail quantile avoids rounding (1 + confidence) / 2 to one.
    z = -NormalDist().inv_cdf((1 - confidence) / 2)
    proportion = n_correct / n_total
    denominator = 1 + z**2 / n_total
    center = (proportion + z**2 / (2 * n_total)) / denominator
    margin = z * sqrt(
        proportion * (1 - proportion) / n_total + z**2 / (4 * n_total**2)
    ) / denominator
    return max(0.0, center - margin), min(1.0, center + margin)
