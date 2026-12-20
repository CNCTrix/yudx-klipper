"""Compare a release zip with a git tag or commit, file by file.

Usage:
    python maintainers/verify_release_zip.py ZIP_OR_URL TAG

The path can be a local zip or an http(s) URL (for example the uploaded
release asset). The check fails on a missing or extra entry, a file whose
bytes differ from the commit (including CRLF/LF changes), or a wrong entry
type. Directory entries are part of the expected archive layout.
"""

import argparse
import io
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def git_bytes(repo, args):
    return subprocess.run(
        ["git", *args],
        cwd=repo,
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    ).stdout


def expected_entries(repo, ref):
    """Return {entry name: blob sha or None for a directory} for ref."""
    git_bytes(repo, ["rev-parse", "--verify", ref + "^{commit}"])
    raw = git_bytes(repo, ["ls-tree", "-r", "-t", "-z", ref])
    entries = {}
    for item in raw.split(b"\0"):
        if not item:
            continue
        meta, path = item.split(b"\t", 1)
        _mode, kind, sha = meta.decode("ascii").split()
        name = path.decode("utf-8")
        if kind == "tree":
            entries[name + "/"] = None
        elif kind == "blob":
            entries[name] = sha
        else:
            raise ValueError("unsupported tree entry: " + name)
    return entries


def load_zip(source):
    source = str(source)
    if source.startswith(("http://", "https://")):
        with urllib.request.urlopen(source, timeout=60) as response:
            data = response.read()
        return zipfile.ZipFile(io.BytesIO(data))
    return zipfile.ZipFile(source)


def verify(repo, ref, source):
    """Return (errors, file count, directory count)."""
    expected = expected_entries(repo, ref)
    errors = []
    try:
        archive = load_zip(source)
    except Exception as exc:  # noqa: BLE001 - report the exact failure to the user
        return ["cannot open zip: {}".format(exc)], 0, 0

    files = {name for name, sha in expected.items() if sha is not None}
    dirs = {name for name, sha in expected.items() if sha is None}

    with archive:
        seen = {}
        for info in archive.infolist():
            name = info.filename
            if name in seen:
                errors.append("duplicate entry: " + name)
                continue
            if "\\" in name or name.startswith("/") or ".." in name.split("/"):
                errors.append("unsafe entry name: " + name)
                continue
            seen[name] = info

        for name in sorted(set(expected) - set(seen)):
            errors.append("missing from zip: " + name)
        for name in sorted(set(seen) - set(expected)):
            errors.append("unexpected in zip: " + name)

        for name in sorted(set(expected) & set(seen)):
            info = seen[name]
            if name in dirs:
                if not info.is_dir():
                    errors.append("expected directory, found file: " + name)
                continue
            if info.is_dir():
                errors.append("expected file, found directory: " + name)
                continue
            data = archive.read(info)
            blob = git_bytes(repo, ["cat-file", "blob", expected[name]])
            if data != blob:
                errors.append("content differs: " + name)

    return errors, len(files), len(dirs)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", help="local zip path or http(s) URL")
    parser.add_argument("ref", help="git tag or commit to compare against")
    parser.add_argument("--repo", default=str(ROOT), help="repository root")
    args = parser.parse_args(argv)

    errors, files, dirs = verify(args.repo, args.ref, args.zip)
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        print(
            "FAILED: {} differences between {} and {}".format(
                len(errors), args.zip, args.ref
            ),
            file=sys.stderr,
        )
        return 1
    print(
        "OK: {} matches {} ({} files, {} folders)".format(
            args.zip, args.ref, files, dirs
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
