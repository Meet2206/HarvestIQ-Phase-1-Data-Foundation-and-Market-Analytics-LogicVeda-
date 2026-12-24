"""Read-only SHA-256 before/after verification for public data files.

This procedure never writes to an input file. It writes only the checksum
manifest supplied with --manifest. Use the same explicit public-data directory
for both phases:

    python3 "Week 3/verify_public_data_integrity.py" before \
      --input-dir path/to/public_data \
      --manifest "Week 3/public_data_checksums.json"

    python3 "Week 3/verify_public_data_integrity.py" after \
      --input-dir path/to/public_data \
      --manifest "Week 3/public_data_checksums.json"

For one or more explicit files, use --input-file once per file instead of
--input-dir. The script reads input files only; it never writes to them.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def discover(input_dir: Path | None, input_files: list[Path] | None) -> list[Path]:
    if input_files:
        files = sorted(path for path in input_files if path.is_file())
        missing = sorted(path for path in input_files if not path.is_file())
        if missing:
            raise FileNotFoundError(
                "Input file(s) do not exist: " + ", ".join(map(str, missing))
            )
        return files
    if input_dir is None:
        raise ValueError("Provide --input-dir or at least one --input-file")
    if not input_dir.is_dir():
        raise FileNotFoundError(f"Input directory does not exist: {input_dir}")
    return sorted(path for path in input_dir.rglob("*") if path.is_file())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("before", "after"))
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--input-dir", type=Path)
    inputs.add_argument("--input-file", type=Path, action="append")
    parser.add_argument("--manifest", required=True, type=Path)
    args = parser.parse_args()

    files = discover(args.input_dir, args.input_file)
    records = [
        {"path": str(path), "sha256": sha256(path), "size_bytes": path.stat().st_size}
        for path in files
    ]

    if args.phase == "before":
        args.manifest.parent.mkdir(parents=True, exist_ok=True)
        args.manifest.write_text(
            json.dumps({"algorithm": "SHA-256", "files": records}, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"Recorded {len(records)} file checksum(s) in {args.manifest}")
        if not records:
            print("NO_FILES_FOUND: no public data files were available to hash")
        return 0

    if not args.manifest.is_file():
        raise FileNotFoundError(f"Before-checksum manifest does not exist: {args.manifest}")
    saved = json.loads(args.manifest.read_text(encoding="utf-8"))
    expected = {item["path"]: item["sha256"] for item in saved.get("files", [])}
    current = {item["path"]: item["sha256"] for item in records}
    missing = sorted(set(expected) - set(current))
    added = sorted(set(current) - set(expected))
    changed = sorted(path for path in expected.keys() & current.keys() if expected[path] != current[path])

    if missing or added or changed:
        print("CHECKSUM_FAIL")
        if missing:
            print("Missing files:", ", ".join(missing))
        if added:
            print("Added files:", ", ".join(added))
        if changed:
            print("Changed files:", ", ".join(changed))
        return 1

    print(f"CHECKSUM_MATCH: {len(records)} file(s) unchanged")
    if not records:
        print("NO_FILES_FOUND: no public data files were available to verify")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
