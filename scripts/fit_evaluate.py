"""Tunes and fits a multinomial logistic regression model and evaluates it on test data."""

import pickle
from pathlib import Path
import click
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold, LeaveOneGroupOut
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from math import sqrt
from statistics import NormalDist

plt.rcParams.update({
    "font.size": 12,
    "axes.labelsize": 12,
    "legend.fontsize": 11,
    "figure.dpi": 120,
})

FEATURES = [
    "bill_length_mm",
    "bill_depth_mm",
    "flipper_length_mm",
    "body_mass_g",
]
TARGET = "species"
SPECIES_ORDER = ["Adelie", "Chinstrap", "Gentoo"]


@click.command()
@click.option(
    "--training-data",
    type=str,
    required=True,
    help="Path to the cleaned training CSV file.",
)
@click.option(
    "--test-data",
    type=str,
    required=True,
    help="Path to the cleaned test CSV file.",
)
@click.option(
    "--results-to",
    type=str,
    required=True,
    help="Directory path where model evaluation tables and figures will be saved.",
)
@click.option(
    "--model-to",
    type=str,
    required=True,
    help="Path (including filename) where the fitted model pickle will be saved.",
)
@click.option(
    "--seed",
    type=int,
    default=522,
    help="Random seed for reproducible model fitting and cross-validation.",
)
def main(training_data, test_data, results_to, model_to, seed):
    """Fit hyperparameter-tuned logistic regression and save model and test results."""
    out_dir = Path(results_to)
    out_dir.mkdir(parents=True, exist_ok=True)

    model_path = Path(model_to)
    model_path.parent.mkdir(parents=True, exist_ok=True)

    train_fit = pd.read_csv(training_data)
    test_fit = pd.read_csv(test_data)

    # Fit pipeline with 5-fold stratified cross-validation
    pipeline = Pipeline(
        [
            ("scale", StandardScaler()),
            (
                "model",
                LogisticRegression(max_iter=5000, random_state=seed),
            ),
        ]
    )
    search = GridSearchCV(
        pipeline,
        param_grid={"model__C": [0.01, 0.1, 1.0, 10.0, 100.0]},
        scoring="f1_macro",
        cv=StratifiedKFold(n_splits=5, shuffle=True, random_state=seed),
    )
    search.fit(train_fit[FEATURES], train_fit[TARGET])

    fitted_model = search.best_estimator_.named_steps["model"]
    coefficients = pd.DataFrame(
        fitted_model.coef_.T,
        index=FEATURES,
        columns=fitted_model.classes_,
    )
    coefficients.index.name = "Measurement"
    coefficients.to_csv(out_dir / "model_coefficients.csv")

    feature_labels = {
        "bill_length_mm": "Bill length",
        "bill_depth_mm": "Bill depth",
        "flipper_length_mm": "Flipper length",
        "body_mass_g": "Body mass",
    }

    ax = coefficients.rename(index=feature_labels).plot.barh(
        figsize=(8, 5),
        color=["#E69F00", "#CC79A7", "#009E73"],
    )
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set_xlabel("Coefficient per training standard deviation")
    ax.set_ylabel("Body measurement")
    ax.legend(title="Species")
    ax.invert_yaxis()

    fig = ax.get_figure()
    fig.tight_layout()
    fig.savefig(out_dir / "model_coefficients.png")
    plt.close(fig)
    year_results = []
    outer_cv = LeaveOneGroupOut()

    for fit_idx, valid_idx in outer_cv.split(
        train_fit[FEATURES],
        train_fit[TARGET],
        groups=train_fit["year"],
    ):
        fold_train = train_fit.iloc[fit_idx]
        fold_valid = train_fit.iloc[valid_idx]

        year_search = GridSearchCV(
            pipeline,
            param_grid={"model__C": [0.01, 0.1, 1.0, 10.0, 100.0]},
            scoring="f1_macro",
            cv=LeaveOneGroupOut(),
            error_score="raise",
        )
        year_search.fit(
            fold_train[FEATURES],
            fold_train[TARGET],
            groups=fold_train["year"],
        )
        year_predicted = year_search.predict(fold_valid[FEATURES])

        year_results.append(
            {
                "Held-out year": int(fold_valid["year"].iloc[0]),
                "Training birds": len(fold_train),
                "Validation birds": len(fold_valid),
                "Selected C": year_search.best_params_["model__C"],
                "Accuracy": accuracy_score(
                    fold_valid[TARGET], year_predicted
                ),
                "Macro-F1": f1_score(
                    fold_valid[TARGET],
                    year_predicted,
                    labels=SPECIES_ORDER,
                    average="macro",
                    zero_division=0,
                ),
            }
        )

    pd.DataFrame(year_results).to_csv(
        out_dir / "year_validation.csv", index=False
    )

    # Save fitted model
    with open(model_path, "wb") as f:
        pickle.dump(search, f)

    # Table 2: Cross-validation scores
    cv_scores = pd.DataFrame(search.cv_results_)[
        ["param_model__C", "mean_test_score", "std_test_score"]
    ].sort_values("param_model__C")
    cv_scores.columns = ["Penalty setting C", "Mean macro-F1", "Standard deviation"]
    cv_scores.round(3).to_csv(out_dir / "cv_scores.csv", index=False)

    # Table 3: Final test-set evaluation metrics
    predicted = search.predict(test_fit[FEATURES])

    n_test = len(test_fit)
    test_accuracy = accuracy_score(test_fit[TARGET], predicted)
    z = NormalDist().inv_cdf(0.975)

    denominator = 1 + z**2 / n_test
    center = (test_accuracy + z**2 / (2 * n_test)) / denominator
    margin = (
        z
        * sqrt(
            test_accuracy * (1 - test_accuracy) / n_test
            + z**2 / (4 * n_test**2)
        )
        / denominator
    )

    accuracy_ci_lower = max(0.0, center - margin)
    accuracy_ci_upper = min(1.0, center + margin)

    test_metrics = pd.DataFrame(
        {
            "Metric": [
                "Accuracy",
                "Macro-F1",
                "Accuracy 95% CI lower",
                "Accuracy 95% CI upper"
            ],
            "Value": [
                accuracy_score(test_fit[TARGET], predicted),
                f1_score(test_fit[TARGET], predicted, average="macro"),
                accuracy_ci_lower,
                accuracy_ci_upper
            ],
        }
    )
    test_metrics.round(3).to_csv(out_dir / "test_metrics.csv", index=False)

    # Figure 4: Confusion matrix on the cleaned test set
    matrix = confusion_matrix(
        test_fit[TARGET],
        predicted,
        labels=SPECIES_ORDER,
    )
    fig, ax = plt.subplots(figsize=(5.6, 4.6))
    ax.imshow(matrix, cmap="Blues")
    ax.set_xticks(range(len(SPECIES_ORDER)), SPECIES_ORDER)
    ax.set_yticks(range(len(SPECIES_ORDER)), SPECIES_ORDER)
    ax.set_xlabel("Predicted species")
    ax.set_ylabel("Observed species")
    for row in range(matrix.shape[0]):
        for column in range(matrix.shape[1]):
            ax.text(
                column,
                row,
                str(matrix[row, column]),
                ha="center",
                va="center",
                color="black",
            )
    fig.tight_layout()
    fig.savefig(out_dir / "confusion_matrix.png")
    plt.close(fig)


if __name__ == "__main__":
    main()
