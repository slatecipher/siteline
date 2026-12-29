# Contributing to siteline

Thanks for your interest in siteline. It's a personal project maintained in spare time, so replies to issues and pull requests may take a while.

## Issues

- **Bugs:** use the [bug report](https://github.com/slatecipher/siteline/issues/new?template=bug.yml) form. It asks for a minimal example that reproduces the problem, what you expected to happen, and your versions.
- **UniFi Protect:** say whether it works on your devices with the [Protect report](https://github.com/slatecipher/siteline/issues/new?template=protect.yml) form.
- **Features:** describe the use case first, then the solution you have in mind.

For anything bigger than a small fix, please open an issue to discuss it before you start on a pull request.

To report a security vulnerability, follow [SECURITY.md](SECURITY.md) instead of opening a public issue.

## Development setup

You need Python 3.12 or newer and [uv](https://docs.astral.sh/uv/). Fork the repository, clone your fork, and run:

```bash
uv sync --all-groups --reinstall-package siteline
make check   # lint, type check, and tests
```

The OpenAPI specs siteline is modeled on are Ubiquiti's, so the repository doesn't hold them. `make check` downloads them from `developer.ui.com` the first time, as `make specs` does. `spec/specs.toml` lists each one's URL and checksum. Never commit a spec.

uv installs the package in editable mode, so your changes to `src/` take effect right away. Its metadata, such as the version `siteline.__version__` reports, is read from the installation: after changing `pyproject.toml`, run the `uv sync` command again.

Other useful commands:

```bash
make lint                                           # format and auto-fix with ruff, then make docs
make docs                                           # copy the samples into the docs, fill the reference, join llms-full.txt
make typecheck                                      # pyright, strict on src/, docs_src/, scripts/ and mcp-package/
uv run pytest test/test_filters.py::test_name --no-cov   # run a single test
make specs                                          # download the specs, which the tests need
make specs-check                                    # see whether Ubiquiti has published newer specs
make models                                         # regenerate the models from the spec
make conformance                                    # check the clients against their specs
```

When you change code:

- New code in `src/` needs complete type annotations. Pyright checks `src/`, `docs_src/`, `scripts/` and `mcp-package/` in strict mode.
- Add tests for new behavior and for bug fixes. `make test` prints a coverage report.
- Tests never reach the network or a real console: send requests through `httpx2.MockTransport`, as ClientX's [testing guide](https://github.com/slatecipher/ClientX/blob/mainline/docs/testing.md) shows. pytest runs in its recommended `importlib` import mode, where test modules can't import helper modules, so share test helpers as fixtures in `conftest.py`. It also runs in strict mode: an unregistered marker or a duplicate parametrize ID is an error.
- Never put an API key in code, tests or docs. Read it from an environment variable, such as `UNIFI_API_KEY`.
- Never commit raw answers from a console: they hold WiFi passphrases and the network's addresses and names. Keep them outside the repository, redact them with `scripts/redact_samples.py`, read the result, and copy the samples a test needs into `test/fixtures/live/`.
- Don't edit the generated models in `src/siteline/network/models/` (each says so at its top) by hand: change `scripts/gen_models.py` and run `make models`. The tests fail while they differ.
- Ruff formats and lints the code with a 120-character line limit, and checks that docstrings and comments wrap at 80 (W505). `make lint` fixes most issues for you, but not W505: rewrap those lines yourself.
- Write docstrings by [Docstrings](#docstrings), and pages in `docs/` and the README by [Writing docs](#writing-docs).

## Updating a spec

A workflow runs `make specs-check` each Monday, and opens an issue labeled `new spec` when Ubiquiti publishes a version, or changes one. To move to it:

1. Change the spec's `url` in `spec/specs.toml` and run `make specs`. It refuses the download, and prints its SHA-256.
2. Put that in `sha256` and run `make specs` again. It keeps the version it replaces, as `spec/network.previous.json`, so you can compare the two.
3. Run `make models` and read the diff. Site Manager's models are written by hand.
4. Run `make conformance`. Fix each difference it reports, or record it in `conformance.toml` with the reason.
5. Update `NETWORK_VERSIONS` and `docs/compatibility.md`, then run `make docs`. The tests fail while either differs from `spec/specs.toml`. No other page names the versions, and an example such as `7.4.120` can stay.

## Docstrings

Docstrings follow the [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings), kept short: don't restate what the signature, type hints and names already say. Ruff checks the layout with its `D` rules and the Google convention.

- **When to write one:**
  - Public modules, classes, and complex functions: always. A module docstring says what the module does, with an example.
  - Simple public functions: a one-line docstring only (`"""Do X."""`). Leave out `Args:`, `Returns:` and `Raises:` when the signature and type hints make them obvious. Endpoints are the exception: see "Written for a model" below.
  - Private helpers (`_helper`): none, unless the logic is non-obvious or tricky, or has side effects.
  - Standard dunder methods (`__str__`, `__repr__`, `__eq__`): none. Document `__init__` only if it takes non-trivial arguments or has setup side effects. Ruff's D105 and D107 are off for this.
  - Test functions (`test_*`): none. The name says what the test checks.
- **Written for a model:** some docstrings reach AI models through ClientX's tools. An endpoint's docstring up to its first section is its tool's description, and its `Args:` entries describe the arguments. A model's class docstring and its fields' `Field(description=...)` describe the tool's result. Write them for a reader who sees nothing else, as ClientX's [guide](https://github.com/slatecipher/ClientX/blob/mainline/docs/tools.md#writing-descriptions-for-a-model) says:
  - Start an endpoint's docstring with what it does, in one line. In the paragraph after it, say when to use it, rather than a similar endpoint, and what to expect: side effects, limits and errors. `Returns:`, `Raises:` and the other sections never reach the model.
  - Give each argument's and field's format, unit and allowed values, such as `11.1.61` or seconds, and let types say what they can: a `Literal` lists the allowed values.
- **No bloat:**
  - Don't repeat type hints: no `(int)` or `(str)` in `Args:` or `Returns:`.
  - No filler, such as `name: The name.` If every parameter is self-explanatory, leave out `Args:`. Ruff's D417 wants every parameter once there's an `Args:` section, so when only one needs explaining, explain it in the description instead.
  - Use the description for why, edge cases, units (seconds or milliseconds), mutations, and exceptions callers must handle.
- **Format:**
  - Use triple double quotes, and wrap lines at 80 characters, though code wraps at 120. Ruff's W505 checks this, for comments too.
  - Start with a one-line imperative summary that ends with a period, such as `"""Fetch one adopted device."""`, and follow it with a blank line if more follows. The summary fits on one line.
  - Write section headers exactly as `Args:`, `Returns:`, `Yields:`, `Raises:` and `Attributes:`. Indent their content 4 spaces, with a hanging indent for wrapped lines.
  - Leave out `Returns:` for a function that returns `None`.
  - Mark code with single backticks, as in `` `name` ``. It's Markdown, which a model reads as meant; reStructuredText's double backticks reach it raw.
  - A private helper that checks something names its exception in the summary, such as `` """Raise `ssl.SSLCertVerificationError` unless the key has `pin`.""" ``, rather than in a `Raises:` section.

## Writing docs

The guide in `docs/` follows the shape of ClientX's [Writing docs](https://github.com/slatecipher/ClientX/blob/mainline/CONTRIBUTING.md#writing-docs): short sections, each a task with an example. [Pinning the console's key](docs/connecting.md#pinning-the-consoles-key) follows every rule below, so compare a draft with it.

### Pages

- A guide page shows the common case of each task. Every option, limit and detail goes in the [API reference](docs/reference.md) or the method's docstring, which the page links to.
- The README shows each feature once, in a few lines, and links to its page. Its links are absolute, to the repository on GitHub, as PyPI shows the README too.
- The [API reference](docs/reference.md) shows each of the package's names from its docstring. Write the docstring, mark the name's place with a block, and `make docs` fills it:

  ```markdown
  <!-- api: siteline.console_key -->
  <!-- /api -->
  ```

- The reference's method tables are written by hand. A new endpoint goes in its area's table, and `test_docs.py` fails until it's there.
- `llms.txt` links every page in `docs/`, but the guide's index. `make docs` joins it and those pages into `llms-full.txt`, so add a new page to `llms.txt`, and don't edit `llms-full.txt`.
- Say "UniFi" and "Ubiquiti" only to name what siteline works with. Never suggest that Ubiquiti makes or supports siteline.
- Lead with the key pin wherever a page connects to a console on your network. Mention `verify=False` only to say what it costs.

### Sections

- Name a section for the reader's task, such as "Pinning the console's key", not for the function, `console_key`.
- Open with one sentence that says when you'd want it and what to use, then show the example.
- Give each variation its own sentence and example, under its own heading if it's a task of its own.
- Keep a section to about 100 words of prose. A longer one usually holds two tasks.
- Put edge cases last, in a GitHub alert, or move them to the reference:
  - `> [!NOTE]` or `> [!TIP]`, for most.
  - `> [!WARNING]`, for what can expose the API key, cut off access or lose settings.

### Sentences and lists

- Write one fact per sentence, and one point per bullet. Most sentences fit in 15 words.
- Give the reason in a clause, not a paragraph: "A console's certificate is self-signed, so Python's usual check refuses it."
- Open a bullet that names a case with the case in bold, then explain it.
- Put a list of names, such as methods, fields or errors, in a sub-bullet under its point, never in parentheses or mid-sentence:

  ```markdown
  - **The API key was missing or wrong.** UniFi OS answered, so the request never reached UniFi Network.
    - Model: `ConsoleError`.
  ```

- Recommend with the reason and the trade-off, rather than "Don't ...". Keep hard rules for what fails, such as what raises `ValueError` before sending.
- Write "siteline", not "we": "What siteline leaves out".
- Keep inline code to a name or a short value, such as `api.sites.default()` or `limit=0`. Put a call, a setting or an error message in a block after the sentence that introduces it.

### Samples

- Write each example as a module in `docs_src/<page>/<name>.py`. Ruff and pyright check it like other code, and `test/test_docs.py` runs it up to its first request.
- A page shows a copy of the sample after a comment that names its file:

  ```markdown
  <!-- docs_src/connecting/key_pin.py -->
  ```

- Edit the file, not the copy, then run `make docs`. `make lint` and `make check` run it too.
- The tests fail while:
  - A copy is out of date.
  - A ```` ```python ```` block has no file.
- Fence a block that's deliberately incomplete as ```` ```python no-check ````.
- Keep a sample to what its section shows. Give a variation its own small sample, rather than a comment in a larger one.
- Read secrets from the environment, as `os.environ["UNIFI_API_KEY"]` and `os.environ["UNIFI_KEY_PIN"]`, and use `192.168.1.1` as the console's address.

## Pull requests

- Keep each pull request to one change, on a branch named `<type>/<short-description>`, for example `feat/blocking`.
- In the description, say what changed and why, and how you tested it. If the pull request resolves an issue, add `Closes #N`.
- For changes users will notice, add an entry under `## [Unreleased]` in [CHANGELOG.md](CHANGELOG.md), and update [README.md](README.md), the guide in [docs/](docs/README.md) and [llms.txt](llms.txt) where they describe the behavior. A new endpoint goes in the [API reference](docs/reference.md).
- CI must pass: lint, type check, tests on Python 3.12 to 3.15 and on the lowest supported dependency versions, and a build of the package.
- Pull requests are squash-merged, so each one becomes a single commit on `mainline`. That commit's subject comes from the pull request title, or from the commit subject when there is only one commit. Use the format below for both.

## Commit messages

A subject line, a blank line, then a bullet list of the changes. Put any note, such as "No behavior changes", as the last bullet.

```
<type>: <Summary in the imperative, capitalized, no period>

- First change
- Second change
- Note
```

For example:

```
feat: Add the DNS policy endpoints

- Add `api.dns_policies`, sync and async, with its seven kinds of policy.
- Mark updates and deletes destructive and idempotent.
```

| Type | Use for | Label |
|---|---|---|
| `feat` | New features and public API | `enhancement` |
| `fix` | Bug fixes | `bug` |
| `docs` | Documentation only | `documentation` |
| `refactor` | Internal changes with no change in behavior | `refactor` |
| `ci` | GitHub Actions workflows and Dependabot configuration | `ci` |
| `chore` | Packaging, tooling, and dependency updates | `maintenance` |

The maintainer applies the labels. More labels mark special cases:

- `breaking change`: the change can break code that uses siteline. Say so in the pull request description and in the changelog entry.
- `new spec`: the weekly check found a spec Ubiquiti published or changed. The workflow applies it.
- `release`: preparing or publishing a release.

Dependabot's update pull requests get the `dependencies` label automatically.

## Releasing (maintainer)

`.github/workflows/release.yml` publishes to PyPI with Trusted Publishing, so no API tokens are stored.

1. On an up-to-date `mainline` with a clean working tree, run `make release-pr`. It needs the `gh` CLI, logged in. It works out the next version from `## [Unreleased]` in `CHANGELOG.md`, by the rules in [Versions](#versions), and renames that section to `## [X.Y.Z] - YYYY-MM-DD`. It sets `version` in `pyproject.toml` with the latest uv, which relocks, then commits on `chore/release-X.Y.Z`, pushes to the remote `mainline` tracks, and opens the release pull request. Last, it creates a draft GitHub release, `vX.Y.Z`, with the version's changelog section as its notes. To choose the version yourself, run `make release-pr VERSION=X.Y.Z`.
2. Review the pull request and merge it. If you change the changelog in it, update the draft's notes: `uv run python scripts/release.py notes X.Y.Z | gh release edit vX.Y.Z --notes-file -`.
3. Optional dry run: `gh workflow run release.yml` builds `mainline` and publishes it to TestPyPI only.
4. Right after merging, publish the draft release, on GitHub or with `gh release edit vX.Y.Z --draft=false`. That tags `vX.Y.Z` on `mainline` and starts the Release workflow, which checks that the tag matches the project version, builds and smoke-tests the package, publishes it to TestPyPI, and waits for your approval on the `pypi` environment before it publishes to PyPI. Then it asks for approval again to publish `siteline-mcp`, attaches the Claude Desktop bundle to the release, and updates the MCP Registry.

### The MCP package

`mcp-package/` holds the sources of the `siteline-mcp` package, the Claude Desktop bundle and the MCP Registry entry. Their version is a `0.0.0` placeholder: `make mcp-package` builds them into `dist-mcp/` with siteline's version.

Before the first release with it, add a pending publisher for `siteline-mcp` on PyPI, with this repository, `release.yml` and the `pypi` environment.

### Versions

siteline follows [Semantic Versioning](https://semver.org/). Before 1.0:

- A release with only fixes is a patch, such as 0.1.0 to 0.1.1.
- A release with a new feature or a breaking change is a minor version, such as 0.1.1 to 0.2.0. Label breaking changes `breaking change` and call them out in the changelog.
- Choose the version when releasing, from everything under `## [Unreleased]`, not in each pull request. `make release-pr` applies these rules: a patch if `[Unreleased]` has only `Fixed` or `Security` sections, and a minor version otherwise.
- Documentation changes don't need a release: the guide in `docs/` is read on GitHub. PyPI shows the README from the last release, so a README change reaches PyPI with the next one. Release a patch for it only if the PyPI page is wrong in a way that can't wait.

## License

By contributing, you agree that your contributions are licensed under the [MIT License](LICENSE).
