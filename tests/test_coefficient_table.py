"""Check that model coefficients retain the right labels and values."""

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import LogisticRegression

from src.coefficient_table import coefficient_table


def test_feature_and_class_order_are_preserved():
    model = SimpleNamespace(
        classes_=np.array(['Gentoo', 'Adelie', 'Chinstrap']),
        coef_=np.array([[1., 2.], [3., 4.], [5., 6.]]),
    )
    expected = pd.DataFrame(
        {'Gentoo': [1., 2.], 'Adelie': [3., 4.], 'Chinstrap': [5., 6.]},
        index=pd.Index(['mass', 'bill'], name='Measurement'),
    )
    pd.testing.assert_frame_equal(coefficient_table(model, ['mass', 'bill']), expected)


def test_accepts_a_real_fitted_multiclass_estimator():
    x = np.array([[-3., 0.], [-2., 1.], [0., -3.], [1., -2.], [3., 3.], [4., 3.]])
    model = LogisticRegression().fit(x, ['A', 'A', 'B', 'B', 'C', 'C'])
    table = coefficient_table(model, ['bill', 'mass'])
    np.testing.assert_allclose(table.to_numpy().T, model.coef_)
    assert table.columns.tolist() == model.classes_.tolist()
    assert table.index.tolist() == ['bill', 'mass']


def test_single_feature_with_zero_coefficients():
    model = SimpleNamespace(classes_=['A', 'B', 'C'], coef_=np.zeros((3, 1)))
    table = coefficient_table(model, ['bill'])
    assert table.shape == (1, 3)
    assert table.loc['bill'].tolist() == [0., 0., 0.]


@pytest.mark.parametrize(
    'model,features',
    [(LogisticRegression(), ['bill']),
     (SimpleNamespace(classes_=['A', 'B'], coef_=[[1.]]), ['bill']),
     (SimpleNamespace(classes_=['A', 'B', 'C'], coef_=np.zeros((3, 2))), ['bill']),
     (SimpleNamespace(classes_=['A', 'B', 'C'], coef_=np.zeros((3, 2))), ['bill', 'bill']),
     (SimpleNamespace(classes_=['A', 'B', 'C'], coef_=[[np.nan], [0.], [1.]]), ['bill'])],
)
def test_invalid_models_or_features_raise_clear_errors(model, features):
    with pytest.raises(ValueError):
        coefficient_table(model, features)
