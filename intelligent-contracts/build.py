#!/usr/bin/env python3
"""Build the deployable single-file contracts in dist/ from the modules in src/.

A GenLayer contract is deployed as one Python file, and the factory deploys each oracle
kind from source it holds as a string, so every kind must be self-contained. The shared
code (validation, consensus, error taxonomy, attempt log, policy, void) lives once in
src/common/ and is inlined into each target here, in a fixed order, under one header.

    python3 intelligent-contracts/build.py           # write dist/
    python3 intelligent-contracts/build.py --check   # fail if dist/ is out of date

Rules for src/ modules: no imports (the header in src/_header.py has them all); a line
ending in "# build:strip" is dropped from the output.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
DIST = ROOT / "dist"

COMMON = [
    "common/errors.py",
    "common/text.py",
    "common/validation.py",
]
ORACLE_COMMON = COMMON + [
    "common/consensus.py",
    "common/oracle_base.py",
]

# dist file -> (kind name or None, modules in order)
TARGETS: dict[str, list[str]] = {
    "IntelligentOracleWeb.py": ORACLE_COMMON + ["kinds/web.py"],
    "IntelligentOracleTweetProxy.py": ORACLE_COMMON + ["kinds/tweet_proxy.py"],
    "IntelligentOracleFactory.py": COMMON + ["factory.py"],
}

# kind name -> dist file. Read by tests and scripts/deploy.ts (keep in sync).
KINDS = {
    "web": "IntelligentOracleWeb.py",
    "tweet_proxy": "IntelligentOracleTweetProxy.py",
}


def _module_body(rel: str) -> str:
    text = (SRC / rel).read_text(encoding="utf-8")
    lines = [line for line in text.splitlines() if not line.rstrip().endswith("# build:strip")]
    for line in lines:
        stripped = line.strip()
        if stripped.startswith(("import ", "from ")) and not line.startswith((" ", "\t")):
            raise SystemExit(f"{rel}: top-level import not allowed in src modules: {stripped}")
    return "\n".join(lines).strip("\n")


def render(target: str) -> str:
    parts = [(SRC / "_header.py").read_text(encoding="utf-8").strip("\n")]
    for rel in TARGETS[target]:
        parts.append(f"# ===== src/{rel} =====\n\n{_module_body(rel)}")
    return "\n\n\n".join(parts) + "\n"


def main(argv: list[str]) -> int:
    check = "--check" in argv
    DIST.mkdir(exist_ok=True)
    stale = []
    for target in TARGETS:
        content = render(target)
        path = DIST / target
        if check:
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                stale.append(target)
        else:
            path.write_text(content, encoding="utf-8")
            print(f"wrote {path.relative_to(ROOT.parent)}")
    if stale:
        print("dist/ is out of date: " + ", ".join(stale), file=sys.stderr)
        print("run: python3 intelligent-contracts/build.py", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
