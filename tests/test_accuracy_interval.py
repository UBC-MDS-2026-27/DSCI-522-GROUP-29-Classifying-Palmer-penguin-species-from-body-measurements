"""Check Wilson intervals against known numerical examples."""

import pytest

from src.accuracy_interval import accuracy_interval


def test_interval_for_half_correct():
    assert accuracy_interval(50, 100) == pytest.approx(
        (0.4038315304, 0.5961684696)
    )


def test_interval_with_a_different_confidence_level():
    assert accuracy_interval(80, 100, confidence=0.90) == pytest.approx(
        (0.7266957089, 0.8574979898)
    )


def test_perfect_accuracy_still_has_uncertainty():
    assert accuracy_interval(85, 85) == pytest.approx((0.9567605162, 1.0))


def test_no_correct_predictions_still_has_uncertainty():
    assert accuracy_interval(0, 85) == pytest.approx((0.0, 0.0432394838))


@pytest.mark.parametrize(
    'correct,total,confidence',
    [(1, 0, .95), (-1, 10, .95), (11, 10, .95), (1.5, 10, .95),
     (True, 10, .95), (1, 10, 0), (1, 10, 1), (1, 10, float('nan')),
     (1, 10, '95%')],
)
def test_invalid_inputs_raise_clear_errors(correct, total, confidence):
    with pytest.raises(ValueError):
        accuracy_interval(correct, total, confidence)
