#!/usr/bin/env python3
"""Read-only size and metadata inventory for an explicitly bounded project tree."""

import argparse
from collections import Counter
from contextlib import ExitStack, contextmanager
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import unicodedata


DIRECTORY_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
PROTECTED_NAMES = {
    ".git", ".codex", ".agents", ".env", ".ssh", ".npmrc", ".netrc",
    ".gitignore", ".gitattributes", ".gitmodules", "agents.md", "skill.md",
    "package.json", "package-lock.json", "npm-shrinkwrap.json", "yarn.lock",
    "pnpm-lock.yaml", "bun.lock", "bun.lockb", "pubspec.yaml", "pubspec.lock",
    "package.swift", "package.resolved", "project.pbxproj", "manifest.json",
    "cargo.toml", "cargo.lock", "pyproject.toml", "uv.lock", "poetry.lock",
}
PROTECTED_SUFFIXES = {
    ".ipa", ".apk", ".aab", ".dmg", ".pkg", ".xcarchive", ".dsym", ".app",
    ".sqlite", ".sqlite3", ".db", ".mdb", ".realm", ".duckdb",
    ".mobileprovision", ".provisionprofile", ".p12", ".pem", ".key",
    ".pfx", ".jks", ".keystore", ".cer", ".crt", ".entitlements", ".xcconfig",
    ".fig", ".sketch", ".psd",
}
DATABASE_SIDECARS = (".db-wal", ".db-shm", ".sqlite-wal", ".sqlite-shm",
                     ".sqlite3-wal", ".sqlite3-shm")


def protected_name(name):
    name = name.casefold()
    return (
        name in PROTECTED_NAMES
        or name.startswith((".env.", "readme", "project.private.config."))
        or name.endswith(DATABASE_SIDECARS)
        or Path(name).suffix in PROTECTED_SUFFIXES
    )


def identity(info):
    return (info.st_dev, info.st_ino, info.st_mode, getattr(info, "st_flags", 0))


def metadata(info):
    return identity(info) + (
        info.st_size, info.st_blocks, info.st_nlink, info.st_mtime_ns, info.st_ctime_ns,
    )


@contextmanager
def open_directory(path, parent_fd=None):
    descriptor = os.open(path, DIRECTORY_FLAGS, dir_fd=parent_fd)
    try:
        yield descriptor
    finally:
        os.close(descriptor)


@contextmanager
def open_root(path):
    with ExitStack() as directories:
        descriptor = directories.enter_context(open_directory(path.anchor))
        for part in path.parts[1:]:
            descriptor = directories.enter_context(open_directory(part, descriptor))
        yield descriptor


class Inventory:
    def __init__(self, root, device, seen):
        self.root = root
        self.device = device
        self.seen = seen
        self.complete = True
        self.logical = 0
        self.allocated = 0
        self.findings = Counter()
        self.samples = {}
        self.digest = hashlib.sha256()

    def record(self, relative_path, kind, incomplete=False):
        self.complete = self.complete and not incomplete
        self.findings[kind] += 1
        samples = self.samples.setdefault(kind, [])
        if len(samples) < 8:
            samples.append(str(self.root / relative_path))

    def visit(self, parent_fd, name, relative_path):
        try:
            info = os.stat(name, dir_fd=parent_fd, follow_symlinks=False)
            self.visit_entry(parent_fd, name, relative_path, info)
        except OSError as error:
            self.record(relative_path, f"io_error_{error.errno}", incomplete=True)

    def visit_entry(self, parent_fd, name, relative_path, info):
        if protected_name(name):
            self.record(relative_path, "review_protected_name")

        self.digest.update(os.fsencode(relative_path) + b"\0")
        self.digest.update(repr(metadata(info)).encode("ascii") + b"\0")
        if info.st_dev != self.device:
            self.record(relative_path, "different_volume", incomplete=True)
            return
        if stat.S_ISLNK(info.st_mode):
            self.record(relative_path, "symbolic_link")
            if info.st_nlink > 1:
                self.record(relative_path, "multiple_hard_links")
            self.count_entry(info, relative_path)
            return
        if stat.S_ISDIR(info.st_mode):
            with open_directory(name, parent_fd) as directory_fd:
                if metadata(os.fstat(directory_fd)) != metadata(info):
                    self.record(relative_path, "changed_during_scan", incomplete=True)
                    return
                if not self.count_entry(info, relative_path):
                    return
                for child in sorted(os.listdir(directory_fd)):
                    self.visit(directory_fd, child, relative_path / child)
                if metadata(os.fstat(directory_fd)) != metadata(info):
                    self.record(relative_path, "changed_during_scan", incomplete=True)
        elif stat.S_ISREG(info.st_mode):
            if info.st_nlink > 1:
                self.record(relative_path, "multiple_hard_links")
            self.count_entry(info, relative_path)
        else:
            self.record(relative_path, "special_file")

    def count_entry(self, info, relative_path):
        if stat.S_ISDIR(info.st_mode) or info.st_nlink > 1:
            key = (info.st_dev, info.st_ino)
            if key in self.seen:
                self.record(relative_path, "already_counted")
                return False
            self.seen.add(key)
        self.allocated += info.st_blocks * 512
        if stat.S_ISREG(info.st_mode):
            self.logical += info.st_size
        return True

    def target(self, directory_fd, parts, ancestors, prefix=Path()):
        name = parts[0]
        relative_path = prefix / name
        if len(parts) == 1:
            self.visit(directory_fd, name, relative_path)
            return
        try:
            info = os.stat(name, dir_fd=directory_fd, follow_symlinks=False)
            if protected_name(name):
                self.record(relative_path, "review_protected_ancestor")
            if not stat.S_ISDIR(info.st_mode) or info.st_dev != self.device:
                self.record(relative_path, "unsafe_ancestor", incomplete=True)
                return
            with open_directory(name, directory_fd) as child_fd:
                if identity(os.fstat(child_fd)) != identity(info):
                    self.record(relative_path, "changed_during_scan", incomplete=True)
                    return
                ancestors.append(identity(info))
                self.target(child_fd, parts[1:], ancestors, relative_path)
        except OSError as error:
            self.record(relative_path, f"io_error_{error.errno}", incomplete=True)

    def summary(self, relative_path, ancestors):
        return {
            "path": str(self.root / relative_path),
            "logical_bytes": self.logical,
            "allocated_bytes": self.allocated,
            "complete": self.complete,
            "ancestor_identities": ancestors,
            "fingerprint": self.digest.hexdigest(),
            "findings": {
                kind: {"count": count, "samples": self.samples[kind]}
                for kind, count in self.findings.items()
            },
        }


def unique_targets(parser, values):
    paths = []
    keys = set()
    for value in values:
        parts = tuple(value.split("/"))
        if any(part in {"", ".", ".."} for part in parts):
            parser.error("--target requires exact relative path components")
        key = tuple(unicodedata.normalize("NFC", part).casefold() for part in parts)
        if key in keys:
            parser.error("--target paths must be distinct")
        keys.add(key)
        paths.append(parts)
    if any(key[:length] in keys for key in keys for length in range(1, len(key))):
        parser.error("--target paths must not overlap")
    return paths


def inspect(root, targets):
    entries = []
    seen = set()
    with open_root(root) as directory_fd:
        start = os.fstat(directory_fd)
        paths = targets or [(name,) for name in sorted(os.listdir(directory_fd))]
        for parts in paths:
            inventory = Inventory(root, start.st_dev, seen)
            ancestors = [identity(start)]
            inventory.target(directory_fd, parts, ancestors)
            entries.append(inventory.summary(Path(*parts), ancestors))
        unchanged = metadata(start) == metadata(os.fstat(directory_fd))
        with open_root(root) as current_fd:
            unchanged = unchanged and identity(start) == identity(os.fstat(current_fd))
    root_result = {
        "path": str(root),
        "device": start.st_dev,
        "complete": unchanged and all(entry["complete"] for entry in entries),
        "root_changed_during_scan": not unchanged,
        "entries": entries,
    }
    if not targets:
        root_result["total"] = {
            "logical_bytes": sum(entry["logical_bytes"] for entry in entries),
            "allocated_bytes": start.st_blocks * 512
            + sum(entry["allocated_bytes"] for entry in entries),
        }
    return root_result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="verified, canonical absolute directory")
    parser.add_argument("--target", action="append", default=[], help="exact relative entry")
    args = parser.parse_args()
    if not args.root.is_absolute():
        parser.error("root must be an absolute path")
    targets = unique_targets(parser, args.target)
    try:
        root = args.root.resolve(strict=True)
        if root.anchor == str(root) or root == Path.home().resolve():
            parser.error("scope must be narrower than the filesystem root or home")
        if args.root != root:
            parser.error("verify and pass the canonical root path")
        result = inspect(root, targets)
    except (OSError, RuntimeError) as error:
        print(json.dumps({"complete": False, "error": str(error)}))
        return 1
    print(json.dumps(result, indent=2))
    return 0 if result["complete"] else 1


if __name__ == "__main__":
    sys.exit(main())
