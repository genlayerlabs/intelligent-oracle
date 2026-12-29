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

dist/ is minified (python-minifier, pinned in tests/requirements.txt): comments, docstrings
and blank lines go, and indentation shrinks. Names, annotations and every string stay as
written. Two Bradbury caps force this. One transaction is capped at 32M gas, about 40 KB of
payload, and add_kind sends a whole kind. Harder: GenVM gives one transaction 30,600 bytes
for the messages it emits, and create_oracle emits a deploy message carrying the kind's code
plus the market's kwargs (measured 2026-12-04 with gen_call). The commented kinds were
~36 KB and could not be created at all; minified (~27 KB) a market's kwargs get ~2.5 KB.
The web kind also stores its helpers compressed (PACKED below): ~27.4 KB with the PDF reader.
Read src/ for the code; the header comments in src/_header.py are kept.
"""

from __future__ import annotations

import base64
import re
import sys
import zlib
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
    "IntelligentOracleWeb.py": ORACLE_COMMON + ["common/pdf.py", "common/web_source.py", "kinds/web.py"],
    "IntelligentOracleTweetProxy.py": ORACLE_COMMON + ["kinds/tweet_proxy.py"],
    "IntelligentOracleFactory.py": COMMON + ["factory.py"],
}

# Helpers (no storage, no contract class) stored compressed, so that the web kind keeps room
# for a market's kwargs with the PDF reader inside. Read them in src/; --check compares the text.
PACKED: dict[str, list[str]] = {
    "IntelligentOracleWeb.py": COMMON + ["common/consensus.py", "common/pdf.py", "common/web_source.py"],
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


def _header_comments() -> str:
    """The leading comment block of src/_header.py (runner pin, then a blank line)."""
    lines = []
    for line in (SRC / "_header.py").read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            break
        lines.append(line)
    return "\n".join(lines).rstrip("\n")


def _minify(code: str, pack: bool = False) -> str:
    try:
        import python_minifier
    except ImportError:
        raise SystemExit("python-minifier is required: pip install -r tests/requirements.txt")
    return python_minifier.minify(
        code,
        remove_annotations=pack,  # storage fields and the ABI are declared by annotation
        rename_globals=False,  # names other code, tests and the schema refer to
        rename_locals=pack,  # keeps self (the GenVM linter needs it) and stable output
        hoist_literals=False,
        remove_literal_statements=True,  # docstrings
        combine_imports=False,
        remove_object_base=False,
        remove_builtin_exception_brackets=False,
        constant_folding=False,
        remove_asserts=False,
        remove_debug=False,
    )


def _pack(modules: list[str]) -> str:
    code = _minify("\n\n\n".join(_module_body(rel) for rel in modules), pack=True)
    data = base64.b85encode(zlib.compress(code.encode("utf-8"), 9)).decode("ascii")
    return f"exec(zlib.decompress(base64.b85decode({data!r})).decode(), globals())"


_PACKED_LINE = re.compile(r"exec\(zlib\.decompress\(base64\.b85decode\('([0-9A-Za-z!#$%&()*+;<=>?@^_`{|}~-]+)'\)\)\.decode\(\), ?globals\(\)\)")


def _unpacked(target: str, content: str) -> tuple[str, str]:
    """(the file without its packed code, the packed code): the same whatever zlib version packed it.
    Only the one line that build.py writes is unpacked; anything else is compared as it is."""
    found = [(i, m) for i, line in enumerate(content.split("\n")) if (m := _PACKED_LINE.fullmatch(line))]
    if target not in PACKED or len(found) != 1:
        return content, ""
    at, m = found[0]
    unpacker = zlib.decompressobj()
    code = unpacker.decompress(base64.b85decode(m[1]))
    if not unpacker.eof or unpacker.unused_data:
        return content, ""
    lines = content.split("\n")
    lines[at] = "<packed>"
    return "\n".join(lines), code.decode("utf-8")


def render(target: str) -> str:
    parts = [(SRC / "_header.py").read_text(encoding="utf-8").strip("\n")]
    packed = PACKED.get(target, [])
    if packed:
        parts.append(_pack(packed))
    for rel in TARGETS[target]:
        if rel not in packed:
            parts.append(_module_body(rel))
    return _header_comments() + "\n\n" + _minify("\n\n\n".join(parts)).strip("\n") + "\n"


def main(argv: list[str]) -> int:
    check = "--check" in argv
    DIST.mkdir(exist_ok=True)
    stale = []
    for target in TARGETS:
        content = render(target)
        path = DIST / target
        if check:
            if not path.exists() or _unpacked(target, path.read_text(encoding="utf-8")) != _unpacked(target, content):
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
