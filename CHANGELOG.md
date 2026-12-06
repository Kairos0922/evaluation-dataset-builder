# Changelog

This file records all notable changes. The format follows Keep a Changelog. Versions follow semantic versioning.

## 0.2.2 - 2026-12-06

### Added

- A future plan for the deferred valid text ablation.

### Changed

- Public dataset and example JSON payloads are now English.
- Python comments and docstrings are removed. Code and JSON must be English-only.

## 0.2.1 - 2026-12-06

### Fixed

- Aligned quality gate definitions and check status terms.
- Corrected R0-R6 and I1-I5 descriptions.
- Removed ambiguous terms and passive wording.
- Aligned defect record fields across documents.
- Clarified `NOT_RUN`, `DESIGN_ONLY`, `READY_TO_RUN`, `NOT_CHECKED`, and `NOT_ASSESSED`.
- Corrected the example PASS statement for the unchecked X14 item.

## 0.2.0 - 2026-12-06

### Changed

- Rebuilt the skill as a host-neutral core for dataset construction and quality assurance.
- Rewrote the skill and documentation in English, following ASD-STE100 principles.
- Reduced the skill to seven prose references and three core schemas.
- Removed host-specific installation, compatibility, and evaluation material.
- Replaced the runtime evaluation framework with a core quality standard and manual review.
- Updated the dataset schema path and package checks.

### Added

- `references/definitions.md` for quality status, execution status, source types, scenario buckets, and core terms.
- A six-section quality report check.
- A documentation linter for links, budgets, counts, host names, and process metadata.
- Version checks for `VERSION`, skill frontmatter, changelog, and dataset manifests.
- A regression fixture for tautological grading contracts.

### Removed

- Process reports, run logs, traces, prompts, patches, and experiment ledgers.
- Host-specific workflows, model-specific evaluation runners, and compatibility reports.
- The v0.0.3 trajectory work.
- Legacy dataset v1.0.0.
- The unvalidated composite score, weights, and thresholds.

## 0.0.2 - 2026-11-27

### Added

- Offline dataset quality checks.
- Machine-readable report schemas.
- Capability and regression analysis design.
- Security checks, tests, and release documentation.

### Limits

- No validated composite score.
- No complete runtime evidence.
- No host compatibility certification.

## 0.0.1 - 2026-11-20

### Added

- Initial skill package and dataset contracts.
