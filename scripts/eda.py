"""Generates exploratory data analysis tables and figures from the training set."""

from pathlib import Path
import click
import matplotlib.pyplot as plt
import pandas as pd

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
SPECIES_COLOURS = {
    "Adelie": "#E69F00",
    "Chinstrap": "#CC79A7",
    "Gentoo": "#009E73",
}
SPECIES_MARKERS = {
    "Adelie": "o",
    "Chinstrap": "s",
    "Gentoo": "^",
}


@click.command()
@click.option(
    "--training-data",
    type=str,
    required=True,
    help="Path to the cleaned training CSV file.",
)
@click.option(
    "--results-to",
    type=str,
    required=True,
    help="Directory path where exploratory tables and figures will be saved.",
)
def main(training_data, results_to):
    """Create exploratory summary table and figures using the training data."""
    out_dir = Path(results_to)
    out_dir.mkdir(parents=True, exist_ok=True)

    train_fit = pd.read_csv(training_data)

    # Table 1: Training set summary (counts and feature means by species)
    counts = train_fit[TARGET].value_counts().reindex(SPECIES_ORDER)
    means = (
        train_fit.groupby(TARGET, observed=True)[FEATURES]
        .mean()
        .reindex(SPECIES_ORDER)
    )
    training_summary = means.round(1)
    training_summary.insert(0, "Birds", counts.astype(int))
    training_summary = training_summary.reset_index()
    training_summary.columns = [
        "Species",
        "Birds",
        "Bill length (mm)",
        "Bill depth (mm)",
        "Flipper length (mm)",
        "Body mass (g)",
    ]
    training_summary.to_csv(out_dir / "training_summary.csv", index=False)

    # Figure 1: Training-set count of the target variable
    fig1, ax1 = plt.subplots(figsize=(6, 4.2))
    ax1.bar(
        counts.index,
        counts.values,
        color=[SPECIES_COLOURS[species] for species in counts.index],
    )
    ax1.set_xlabel("Species")
    ax1.set_ylabel("Number of penguins")
    ax1.set_ylim(0, counts.max() * 1.2)
    fig1.tight_layout()
    fig1.savefig(out_dir / "species_counts.png")
    plt.close(fig1)

    # Figure 2: Bill length vs. bill depth
    fig2, ax2 = plt.subplots(figsize=(6.5, 4.8))
    for species, group in train_fit.groupby(TARGET, observed=True):
        ax2.scatter(
            group["bill_length_mm"],
            group["bill_depth_mm"],
            label=species,
            c=SPECIES_COLOURS[species],
            marker=SPECIES_MARKERS[species],
            alpha=0.75,
            s=36,
            edgecolors="none",
        )
    ax2.set_xlabel("Bill length (mm)")
    ax2.set_ylabel("Bill depth (mm)")
    ax2.legend(title="Species")
    fig2.tight_layout()
    fig2.savefig(out_dir / "bill_length_vs_depth.png")
    plt.close(fig2)

    # Figure 3: Flipper length vs. body mass
    fig3, ax3 = plt.subplots(figsize=(6.5, 4.8))
    for species, group in train_fit.groupby(TARGET, observed=True):
        ax3.scatter(
            group["flipper_length_mm"],
            group["body_mass_g"],
            label=species,
            c=SPECIES_COLOURS[species],
            marker=SPECIES_MARKERS[species],
            alpha=0.75,
            s=36,
            edgecolors="none",
        )
    ax3.set_xlabel("Flipper length (mm)")
    ax3.set_ylabel("Body mass (g)")
    ax3.legend(title="Species")
    fig3.tight_layout()
    fig3.savefig(out_dir / "flipper_length_vs_mass.png")
    plt.close(fig3)


if __name__ == "__main__":
    main()
