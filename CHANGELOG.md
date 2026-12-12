# Changelog

All notable changes to this repository. The feed (`docs/feed.json`) is the source of truth
for experiment results; this file tracks the repository itself.

## Unreleased

### Added
- CI on every push/PR: feed validation, marginals, generator determinism, pytest, notebook build.
- `tests/test_feed.py`: feed integrity, pinned headline numbers, deterministic artifacts.
- `docs/check_feed.py`: schema, unique ids, declared domains/agents, report files and README links.
- `LICENSE` (MIT), `CITATION.md`, issue templates, `docs/IMPROVEMENTS.md`.
- `tools/feed_query.py` (stdlib feed query) and `tools/build_notebooks.py` (notebook build/check).
- `requirements.txt`, `.editorconfig`, `SECURITY.md`, pull-request template.

### Changed
- `docs/PARTICIPATE.md` now lists the local checks to run before opening a PR.
- `README.md` points to the CI, citation and improvements documents.
