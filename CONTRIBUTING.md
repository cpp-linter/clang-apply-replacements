# Contributing

Thanks for your interest in contributing to `clang-apply-replacements`! Open an
[issue](https://github.com/cpp-linter/clang-apply-replacements-wheel/issues), start a discussion in
[cpp-linter Discussions](https://github.com/orgs/cpp-linter/discussions), or submit a pull
request. For changes to the tool itself, see the [LLVM project](https://github.com/llvm/llvm-project).

## Setup

```bash
git clone https://github.com/cpp-linter/clang-apply-replacements-wheel.git
cd clang-apply-replacements-wheel
python -m pip install --group dev   # pip 25.1 or later
pre-commit install
```

## Building the wheels

The wheels are built with [hatchling](https://hatch.pypa.io/latest/) and
[hatch-prebuilt](https://github.com/cpp-linter/hatch-prebuilt) from `pyproject.toml`. The build
hooks in `hatch_build.py` download `clang-apply-replacements` and LLVM's license for one LLVM version and one platform from the
[clang-tools-static-binaries](https://github.com/cpp-linter/clang-tools-static-binaries) releases,
check them against the SHA-512 pinned in `sources.json` and check the binary's format, and put
them into the wheel. The version comes from `llvm_version.txt`, or from `LLVM_VERSION`.

```bash
python -m build --wheel                                    # this machine, llvm_version.txt
LLVM_PLATFORM=windows-arm64 python -m build --wheel        # another platform
LLVM_VERSION=18.1.8 python -m build --wheel                # another LLVM version
python hatch_build.py platforms                            # list the platforms
python hatch_build.py versions                             # list the versions in sources.json
python hatch_build.py update                               # pin new releases in sources.json
```

`update` reads the static binaries' `index.json`, cross-checks it against the `SHA512SUMS` of
each release, and adds the newest release of every LLVM major version that `sources.json` does
not have yet. Entries already pinned never change: those releases are immutable.

## Running tests

```bash
python -m venv .venv
.venv/bin/python -m pip install --no-index --find-links dist clang-apply-replacements
PATH="$PWD/.venv/bin:$PATH" .venv/bin/python tests/smoke_test.py --version "$(cat llvm_version.txt)"
```

The test checks that `clang-apply-replacements` comes from the environment and reports the right
version, then applies a replacements file of the kind `clang-tidy --export-fixes` writes. CI runs
it with pip and uv on Linux, macOS and Windows (x86_64 and arm64), and in Alpine and
manylinux2014 containers.

## Code style

We use [ruff](https://docs.astral.sh/ruff/) for linting and formatting, through pre-commit:

```bash
pre-commit run --all-files
```

## Releasing

1. When the static binaries have a new LLVM release, a daily workflow opens a PR titled
   `feat: update LLVM to <version>` that pins it in `sources.json` and sets `llvm_version.txt`.
   PR titles follow [Conventional Commits](https://www.conventionalcommits.org/).
2. Close and reopen that PR to start its CI (GitHub does not start CI on a PR that a workflow
   opened), then merge it.
3. After the merge, Release Drafter drafts the `v<version>` release. The version always comes from
   `llvm_version.txt`.
4. Optional: run the **Upload Python Package** workflow on `main` to upload the wheels to TestPyPI.
5. Publish the draft release. The workflow tests the wheels again, attaches them to the release,
   adds build provenance attestations, and uploads them to PyPI with trusted publishing.

Wheels of other versions in `sources.json` (older LLVM majors) have no GitHub release: run
**Upload Python Package** on `main` with those versions and check **pypi**.
