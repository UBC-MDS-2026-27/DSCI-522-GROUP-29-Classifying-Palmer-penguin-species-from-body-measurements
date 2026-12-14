# Changelog

## Fixes from earlier feedback (Milestone 4)

- **TA, Milestone 2:** `requires-python` was `>=3.12`, and the project version was still `0.0.1`. Pinned Python to `==3.12.*` and set the project version to `3.0.0`. ([#52](https://github.com/UBC-MDS-2026-27/DSCI-522-GROUP-29-Classifying-Palmer-penguin-species-from-body-measurements/issues/52))
- **Peer review (reviewer: @wangjams):** the rendered report was stored twice, in `analysis/penguin-species-classification.html` and `docs/index.html`. Stopped tracking the analysis copy and ignored `analysis/*.html`. GitHub Pages still serves `docs/index.html`. ([review comment](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/38#issuecomment-7545873040))
- **Peer review (reviewer: @Rohitb10):** updated the yml header with toc, dates, and echo = false, added inline variables for data count.  ([review comment](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/38#issuecomment-7537133238))
- **Peer review (Gabriella):** added a 95% Wilson confidence interval for test accuracy and explained its assumptions and limitations in the report. ([review comment](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/38#issuecomment-7566327943))
- **Peer review (Gabriella):** added a standardized logistic regression coefficient plot and interpretation, saved the coefficients as CSV, and updated the Makefile to generate and clean the new outputs. ([review comment](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/38#issuecomment-7566327943))
- **Peer review (Gabriella):** added supplementary nested leave-one-year-out validation using only the training set, reported results by year, and explained the limitations. Updated the Makefile to generate and clean the new output. ([review comment](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/38#issuecomment-7566327943))
- **TA, Milestone 1:** updated Code of Conduct as per feedback ([#51](https://github.com/UBC-MDS-2026-27/DSCI-522-GROUP-29-Classifying-Palmer-penguin-species-from-body-measurements/issues/51))
- **TA, Milestone 1:** updated Contributing as per feedback ([#51](https://github.com/UBC-MDS-2026-27/DSCI-522-GROUP-29-Classifying-Palmer-penguin-species-from-body-measurements/issues/51))
