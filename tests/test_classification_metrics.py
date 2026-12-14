"""Check metrics for balanced, unequal, and boundary cases."""

import pandas as pd
import pytest

from src.classification_metrics import classification_metrics


def test_balanced_classes_with_errors():
    result = classification_metrics(['A', 'A', 'B', 'B'], ['A', 'B', 'B', 'B'])
    assert result['Metric'].tolist() == ['Accuracy', 'Macro-F1']
    assert result['Value'].tolist() == pytest.approx([.75, (2 / 3 + .8) / 2])


def test_macro_f1_weights_unequal_classes_equally():
    result = classification_metrics(['A', 'A', 'A', 'B'], ['A', 'A', 'A', 'A'])
    assert result['Value'].tolist() == pytest.approx([.75, 3 / 7])


def test_one_correct_prediction_and_different_pandas_indexes():
    result = classification_metrics(
        pd.Series(['Gentoo'], index=[9]), pd.Series(['Gentoo'], index=[42])
    )
    assert result['Value'].tolist() == [1.0, 1.0]


def test_predicted_only_class_counts_in_macro_f1():
    result = classification_metrics(['Adelie', 'Adelie'], ['Adelie', 'Gentoo'])
    assert result['Value'].tolist() == pytest.approx([.5, 1 / 3])


@pytest.mark.parametrize(
    'observed,predicted',
    [([], []), (['A'], ['A', 'B']), (['A', None], ['A', 'B']),
     ([['A']], [['A']]), ([1], [1])],
)
def test_invalid_labels_raise_clear_errors(observed, predicted):
    with pytest.raises(ValueError):
        classification_metrics(observed, predicted)
