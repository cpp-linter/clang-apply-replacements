"""Check an installed clang-apply-replacements wheel the way a user would use it.

Run it with the Python of the environment the wheel was installed into:

    python tests/smoke_test.py --version 23.1.6

It checks that `clang-apply-replacements` on PATH is the binary from this
environment and reports the expected LLVM version, then applies a
replacements file of the kind `clang-tidy --export-fixes` writes, and checks
that it changed the source and removed the file.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import sysconfig
import tempfile
from pathlib import Path

WINDOWS = sys.platform == "win32"
TOOL = "clang-apply-replacements"

SOURCE = "int main() { return NULL; }\n"
FIXED = "int main() { return 0; }\n"


def replacements(source: Path) -> str:
    """A replacements file that turns NULL in SOURCE into 0."""
    offset = SOURCE.index("NULL")
    # A single-quoted YAML string keeps Windows backslashes as they are.
    return (
        "---\n"
        f"MainSourceFile: '{source}'\n"
        "Diagnostics:\n"
        "  - DiagnosticName: modernize-test\n"
        "    DiagnosticMessage:\n"
        "      Message: use 0\n"
        f"      FilePath: '{source}'\n"
        f"      FileOffset: {offset}\n"
        "      Replacements:\n"
        f"        - FilePath: '{source}'\n"
        f"          Offset: {offset}\n"
        "          Length: 4\n"
        "          ReplacementText: '0'\n"
        "...\n"
    )


def run(*cmd: str) -> str:
    print("+", " ".join(cmd), flush=True)
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        print(result.stdout, result.stderr, sep="\n")
        raise SystemExit(f"command failed with exit code {result.returncode}")
    return result.stdout + result.stderr


def check_installed(llvm: str) -> str:
    """Return the path of the tool, after checking it is this environment's."""
    scripts = Path(sysconfig.get_path("scripts"))
    expected = scripts / (f"{TOOL}.exe" if WINDOWS else TOOL)
    found = shutil.which(TOOL, path=str(scripts) + os.pathsep + os.environ["PATH"])
    if (
        not expected.is_file()
        or found is None
        or Path(found).resolve() != expected.resolve()
    ):
        raise SystemExit(f"{TOOL} on PATH is {found}, expected {expected}")
    out = run(found, "--version")
    if not re.search(rf"version (?<![\d.]){re.escape(llvm)}(?![\d.])", out):
        raise SystemExit(f"{TOOL} --version does not report LLVM {llvm}:\n{out}")
    print(f"ok: {found} is LLVM {llvm}")
    return found


def check_apply(tool: str, work: Path) -> None:
    source = (work / "main.c").resolve()
    source.write_text(SOURCE, newline="\n")
    fixes = work / "fixes"
    fixes.mkdir()
    (fixes / "main.yaml").write_text(replacements(source), newline="\n")
    run(tool, "--remove-change-desc-files", str(fixes))
    text = source.read_text()
    if text != FIXED:
        raise SystemExit(f"unexpected source after the fixes:\n{text}")
    if list(fixes.iterdir()):
        raise SystemExit("--remove-change-desc-files left the replacements file")
    print("ok: clang-apply-replacements applies a clang-tidy fix")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True, help="wheel or LLVM version")
    args = parser.parse_args()

    llvm = ".".join(args.version.split(".")[:3])
    tool = check_installed(llvm)
    with tempfile.TemporaryDirectory() as tmp:
        check_apply(tool, Path(tmp))
    return 0


if __name__ == "__main__":
    sys.exit(main())
