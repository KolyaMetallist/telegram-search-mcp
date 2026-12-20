"""Compute the GitHub Actions Python version test matrix dynamically.

Reads the minimum supported Python version from ``requires-python`` in
pyproject.toml, then asks ``uv`` -- the same tool the CI job uses to
provision Python -- which stable CPython minor series it can actually
install. Emits every minor version from the floor up to the latest one
uv can provide as a JSON array, so the CI matrix never needs a
hardcoded, manually-maintained version list and never drifts from what
the job can really install (uv's own release index can lag behind
other sources, e.g. a brand-new CPython series that only has release
candidates so far).
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

_FINAL_RELEASE_RE = re.compile(r"^\d+\.\d+\.\d+$")  # excludes a/b/rc/dev suffixes


def read_min_version(pyproject_path: Path) -> tuple[int, int]:
    """Extract the minimum Python (major, minor) from ``requires-python``.

    Args:
        pyproject_path: Path to pyproject.toml.

    Returns:
        The minimum supported (major, minor) version tuple.

    Raises:
        ValueError: If no ``requires-python = ">=X.Y"`` line is found.
    """
    text = pyproject_path.read_text(encoding="utf-8")
    match = re.search(r'requires-python\s*=\s*"[^\d]*(\d+)\.(\d+)', text)
    if not match:
        raise ValueError("Could not find requires-python in pyproject.toml")
    return int(match.group(1)), int(match.group(2))


def fetch_installable_minors() -> list[tuple[int, int]]:
    """Ask uv which stable CPython minor series it can install.

    Pre-releases (alpha/beta/rc) are excluded even if uv lists them --
    a minor series only counts once uv has a final X.Y.Z build for it.

    Returns:
        Ascending-sorted list of (major, minor) tuples.
    """
    result = subprocess.run(
        ["uv", "python", "list", "--only-downloads", "--all-versions", "--output-format", "json"],
        capture_output=True,
        text=True,
        check=True,
    )
    entries = json.loads(result.stdout)

    minors = {
        tuple(int(p) for p in entry["version"].split(".")[:2])
        for entry in entries
        if _FINAL_RELEASE_RE.match(entry["version"])
    }
    return sorted(minors)


def main() -> int:
    """Write the computed version matrix to ``GITHUB_OUTPUT`` as JSON.

    Returns:
        Process exit code (0 on success, 1 if no versions matched).
    """
    floor = read_min_version(Path("pyproject.toml"))
    matrix = [
        f"{major}.{minor}"
        for major, minor in fetch_installable_minors()
        if major == floor[0] and (major, minor) >= floor
    ]

    if not matrix:
        print(f"::error::No installable Python versions found at or above {floor[0]}.{floor[1]}")
        return 1

    print(f"Matrix: {matrix}")
    github_output = os.environ.get("GITHUB_OUTPUT")
    if github_output:
        with open(github_output, "a", encoding="utf-8") as out:
            out.write(f"versions={json.dumps(matrix)}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
