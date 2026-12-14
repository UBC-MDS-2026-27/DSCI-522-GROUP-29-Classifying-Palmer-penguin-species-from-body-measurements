# Run the whole analysis and publish the report.
.PHONY: all clean publish tests

all: publish

# Download the raw Palmer penguins table.
data/raw/penguins.csv: scripts/download_data.py
	uv run python scripts/download_data.py --url https://raw.githubusercontent.com/allisonhorst/palmerpenguins/main/inst/extdata/penguins.csv --write-to data/raw/penguins.csv

# Validate, split, and drop rows with a missing measurement.
data/processed/penguins_train.csv data/processed/penguins_test.csv &: data/raw/penguins.csv scripts/clean_split_data.py src/clean_and_split.py
	uv run python scripts/clean_split_data.py --raw-data data/raw/penguins.csv --data-to data/processed --seed 522

# Training-set summary and exploratory figures.
results/training_summary.csv results/species_counts.png results/bill_length_vs_depth.png results/flipper_length_vs_mass.png &: data/processed/penguins_train.csv scripts/eda.py src/training_summary.py
	uv run python scripts/eda.py --training-data data/processed/penguins_train.csv --results-to results

# Cross-validation, test metrics, confusion matrix, and the fitted model.
results/cv_scores.csv results/test_metrics.csv results/confusion_matrix.png results/models/penguin_classifier.pickle results/model_coefficients.csv results/model_coefficients.png results/year_validation.csv &: data/processed/penguins_train.csv data/processed/penguins_test.csv scripts/fit_evaluate.py src/accuracy_interval.py src/classification_metrics.py src/coefficient_table.py
	uv run python scripts/fit_evaluate.py --training-data data/processed/penguins_train.csv --test-data data/processed/penguins_test.csv --results-to results --model-to results/models/penguin_classifier.pickle --seed 522

# Render the report from the saved tables and figures.
analysis/penguin-species-classification.html: analysis/penguin-species-classification.qmd analysis/references.bib results/training_summary.csv results/cv_scores.csv results/test_metrics.csv results/species_counts.png results/bill_length_vs_depth.png results/flipper_length_vs_mass.png results/confusion_matrix.png results/model_coefficients.png results/year_validation.csv
	uv run quarto render analysis/penguin-species-classification.qmd

# Copy the rendered report to the GitHub Pages file.
publish: docs/index.html

docs/index.html: analysis/penguin-species-classification.html
	mkdir -p docs
	cp analysis/penguin-species-classification.html docs/index.html
	touch docs/.nojekyll

# Remove generated files. Keep docs/ for GitHub Pages.
clean:
	rm -f data/raw/penguins.csv
	rm -f data/processed/penguins_train.csv data/processed/penguins_test.csv
	rm -f results/training_summary.csv results/cv_scores.csv results/test_metrics.csv
	rm -f results/species_counts.png results/bill_length_vs_depth.png results/flipper_length_vs_mass.png results/confusion_matrix.png
	rm -f results/models/penguin_classifier.pickle
	rm -f analysis/penguin-species-classification.html
	rm -rf analysis/penguin-species-classification_files
	rm -f results/model_coefficients.csv results/model_coefficients.png
	rm -f results/year_validation.csv

# Run the function tests.
tests:
	uv run python -m pytest
