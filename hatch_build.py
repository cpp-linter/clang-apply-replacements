"""How the clang-apply-replacements wheels are built: hatch-prebuilt does the work.

Each wheel holds clang-apply-replacements of one LLVM version for one
platform, unchanged from the cpp-linter/clang-tools-static-binaries releases.
sources.json pins the SHA-512 of every file this repository can package; the
build refuses a download that does not match.

The wheel version comes from llvm_version.txt, or from LLVM_VERSION when it is
set. Pick the platform with LLVM_PLATFORM (one of `python hatch_build.py
platforms`); without it, the platform of the build machine is used:

    LLVM_VERSION=18.1.8 LLVM_PLATFORM=windows-amd64 python -m build --wheel

`python hatch_build.py update` adds the newest release of every LLVM major
version from the static binaries' index.json to sources.json, and
`python hatch_build.py versions` lists the versions in it.
"""

from pathlib import Path

from hatch_prebuilt.static_binaries import StaticBinariesRecipe


class ClangApplyReplacements(StaticBinariesRecipe):
    name = "clang-apply-replacements"
    tools = ("clang-apply-replacements",)


RECIPE = ClangApplyReplacements(Path(__file__).parent)
get_metadata_hook, get_build_hook = RECIPE.hooks()

if __name__ == "__main__":
    raise SystemExit(RECIPE.main())
