# clang-apply-replacements

[![PyPI](https://img.shields.io/pypi/v/clang-apply-replacements?labelColor=454a63&color=007ec6)](https://pypi.org/project/clang-apply-replacements/)
[![ci](https://img.shields.io/github/actions/workflow/status/cpp-linter/clang-apply-replacements-wheel/test.yml?branch=main&label=ci&labelColor=454a63)](https://github.com/cpp-linter/clang-apply-replacements-wheel/actions/workflows/test.yml)
[![part of cpp-linter](https://img.shields.io/badge/part%20of-cpp--linter-ffc20a?labelColor=454a63)](https://cpp-linter.github.io/)

`clang-apply-replacements`, the LLVM tool that applies the fixes `clang-tidy` exports (YAML files)
to source files, as Python wheels on PyPI. One `pip install` gives you the command on Linux, macOS
and Windows, x86_64 and arm64, with no LLVM installation needed.

[Website](https://cpp-linter.github.io/) ·
[PyPI](https://pypi.org/project/clang-apply-replacements/) ·
[Get started](https://cpp-linter.github.io/getting-started/#just-the-clang-tools) ·
[Discussions](https://github.com/orgs/cpp-linter/discussions)

## Quick start

```bash
pip install clang-apply-replacements        # or: uv tool install clang-apply-replacements
clang-apply-replacements --version
```

> [!TIP]
> In CI, `pipx run clang-apply-replacements` needs no install step.
> [GitHub-hosted runners](https://github.com/actions/runner-images) ship with `pipx`.

## Usage

`clang-tidy --export-fixes` writes the fixes it suggests to a YAML file, and
`clang-apply-replacements` applies every `.yaml` file under the directory you give it. With a
`compile_commands.json` in `build/`:

```bash
mkdir -p fixes
clang-tidy -p build --export-fixes=fixes/main.yaml src/main.cpp
clang-apply-replacements --remove-change-desc-files fixes
```

- clang-tidy does not create the `fixes` directory, so create it first.
- `--remove-change-desc-files` deletes the YAML files after applying them. Applying the same
  file twice edits the source twice and breaks it.
- Use the same LLVM major version as `clang-tidy`: `pip install "clang-apply-replacements==18.*"`
  for clang-tidy 18.

Run `clang-apply-replacements --help` for all options. The
[clang-tidy documentation](https://clang.llvm.org/extra/clang-tidy/) describes `--export-fixes`.

`clang-apply-replacements` is installed straight into the environment's `bin/` (`Scripts\` on
Windows), with no Python wrapper in between. Since 22.1.8, the `clang-tidy` wheel on PyPI also
installs a `clang-apply-replacements` command. In an environment with both packages, the one
installed last provides the command, and uninstalling either one removes it.

## Supported platforms

| Platform | Architecture | Wheel tag |
|----------|-------------|-----------|
| **Linux** (glibc 2.17+ and musl) | x86_64 | `manylinux_2_17_x86_64.manylinux2014_x86_64.musllinux_1_1_x86_64` |
| **Linux** (glibc 2.17+ and musl) | aarch64 | `manylinux_2_17_aarch64.manylinux2014_aarch64.musllinux_1_1_aarch64` |
| **macOS** 15+ | Intel (x86_64) | `macosx_15_0_x86_64` |
| **macOS** 11+ | Apple Silicon (arm64) | `macosx_11_0_arm64` |
| **Windows** | x86_64 | `win_amd64` |
| **Windows** | ARM64 | `win_arm64` |

The Linux binaries are fully static, so one wheel works on both glibc and musl distributions.
The macOS tags carry the minimum macOS version that the binaries declare.

The wheel version is the LLVM version, for example `23.1.6`. A packaging-only fix is released as
`23.1.6.1`.

## Where the binaries come from

The wheels contain the `clang-apply-replacements` binary from the
[clang-tools-static-binaries](https://github.com/cpp-linter/clang-tools-static-binaries) releases,
unchanged. Those are built from the official LLVM source releases, with build provenance
attestations. `sources.json` pins the SHA-512 of every file, and the build refuses any download
that does not match.

This is not an official LLVM project, so report problems with the tool itself
[upstream](https://github.com/llvm/llvm-project/issues).

## Contributing

[Open an issue](https://github.com/cpp-linter/clang-apply-replacements-wheel/issues) for packaging bugs
and feature requests. The [contributing guide](https://github.com/cpp-linter/.github/blob/main/CONTRIBUTING.md)
covers setup and code style, and the [wheel runbooks](https://github.com/cpp-linter/wheels/tree/main/runbooks)
how the wheels are built and released: a bot releases every new LLVM version on its own.

## License

The build scripts and workflows in this repository are released under the
[Apache License 2.0](https://github.com/cpp-linter/clang-apply-replacements-wheel/blob/main/LICENSE.md).
LLVM, and so the wheels, are under the
[Apache License 2.0 with LLVM Exceptions](https://llvm.org/LICENSE.txt); the wheels carry its
license file.
