.PHONY: lint lint-ci typecheck typecheck-tests test test-ci test-live specs specs-check models docs check mcp-package release-pr

# Formats and fixes, then brings the docs up to date with make docs.
lint:
	uv run ruff format src test docs_src scripts mcp-package
	uv run ruff check --fix src test docs_src scripts mcp-package
	$(MAKE) docs

lint-ci:
	uv run ruff format --check src test docs_src scripts mcp-package
	uv run ruff check src test docs_src scripts mcp-package

# Gates CI. Paths on the command line override `include` in pyproject.toml.
typecheck:
	uv run pyright src docs_src scripts mcp-package

# Advisory: reported in CI via continue-on-error, never blocks a merge.
typecheck-tests:
	uv run pyright test

test: specs
	uv run pytest

# CI fails below 95% line coverage.
test-ci: specs
	uv run pytest --cov-fail-under=95

# Checks against a real console, with GET requests only (nothing enforces
# it). Needs UNIFI_HOST and UNIFI_API_KEY, and optionally UNIFI_PORT and
# UNIFI_KEY_PIN. See test/live/README.md.
test-live: specs
	uv run pytest test/live --no-cov -p no:cacheprovider -v

# Downloads the specs spec/specs.toml lists, unless they're there already.
specs:
	uv run python scripts/fetch_specs.py

# Reports specs Ubiquiti has published or changed since. A workflow runs the
# script weekly, and opens an issue. See "Updating a spec" in CONTRIBUTING.md.
specs-check:
	uv run python scripts/check_specs.py

# Regenerates the models from the spec; CI fails while they differ.
models: specs
	uv run python scripts/gen_models.py
	uv run ruff format src/siteline/network/models src/siteline/protect/models

# Checks the clients against their specs, less what conformance.toml records
# as left out or different on purpose.
conformance: specs
	uv run python scripts/conformance.py

# Copies each sample in docs_src/ into the code block that shows it in the docs,
# fills docs/reference.md's generated blocks from the docstrings, then joins
# llms.txt and the pages it lists into llms-full.txt.
docs:
	uv run python scripts/sync_docs.py
	uv run python scripts/api_reference.py
	uv run python scripts/llms_full.py

check: lint typecheck test-ci conformance

# Builds the siteline-mcp package, the Claude Desktop bundle and the MCP
# Registry entry into dist-mcp/. It publishes nothing.
mcp-package:
	uv run python scripts/mcp_package.py

# Opens the release pull request and its draft release, with the version the
# changelog calls for, or VERSION=X.Y.Z. See "Releasing" in CONTRIBUTING.md.
release-pr:
	uv run python scripts/release.py pr $(if $(VERSION),--version $(VERSION))
