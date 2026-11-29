#!/usr/bin/env python3
"""Verify and stage only the public AP FRQ site files. No network is used."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import stat
import zipfile

SITE_FILES = {"index.html", "ap-frq-offline.zip", "release.json", "SHA256SUMS.txt", ".nojekyll"}
REPO_FILES = SITE_FILES | {"README.md", "scripts/verify-release.py", ".github/workflows/pages.yml"}
RELEASE_KEYS = {"format", "appId", "version", "builtAt", "htmlSha256", "offlineZipSha256", "offlineHtml", "siteFiles"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify(root, expected=None):
    root = Path(root).resolve()
    found = set()
    for path in root.rglob("*"):
        relative = path.relative_to(root)
        if relative.parts[0] == ".git":
            continue
        if path.is_symlink():
            raise ValueError("Symlink is not permitted: " + str(relative))
        if path.is_file():
            if path.stat().st_nlink != 1:
                raise ValueError("Hard-linked file is not permitted: " + str(relative))
            found.add(relative.as_posix())
    if found != REPO_FILES:
        raise ValueError("Repository file allowlist mismatch: " + repr(sorted(found ^ REPO_FILES)))
    if (root / ".nojekyll").read_bytes() != b"":
        raise ValueError(".nojekyll must be empty")
    html = (root / "index.html").read_bytes()
    zipped = (root / "ap-frq-offline.zip").read_bytes()
    if len(html) > 8 * 1024 * 1024 or len(zipped) > 16 * 1024 * 1024:
        raise ValueError("Release exceeds the bounded artifact size")
    html.decode("utf-8")
    release = json.loads((root / "release.json").read_text())
    if set(release) != RELEASE_KEYS or release["format"] != "ap-frq-site-v1" or release["appId"] != "apcsa_frq":
        raise ValueError("Unexpected public release metadata")
    if release["offlineHtml"] != "ap-frq.html" or sorted(release["siteFiles"]) != sorted(SITE_FILES):
        raise ValueError("Unexpected site-file allowlist")
    if release["htmlSha256"] != digest(html) or release["offlineZipSha256"] != digest(zipped):
        raise ValueError("Release hash mismatch")
    if expected is not None and (not re.fullmatch(r"[a-f0-9]{64}", expected) or expected != digest(html)):
        raise ValueError("Reviewed HTML hash does not match")
    with zipfile.ZipFile(root / "ap-frq-offline.zip") as archive:
        entries = archive.infolist()
        if archive.comment or len(entries) != 1 or entries[0].filename != "ap-frq.html":
            raise ValueError("Offline ZIP must contain only ap-frq.html")
        entry = entries[0]
        mode = entry.external_attr >> 16
        if entry.is_dir() or stat.S_ISLNK(mode) or entry.flag_bits & 1 or entry.file_size != len(html):
            raise ValueError("Invalid offline HTML entry")
        if archive.read(entry) != html:
            raise ValueError("Hosted and offline HTML are not byte-identical")
    sums = {}
    for line in (root / "SHA256SUMS.txt").read_text().splitlines():
        match = re.fullmatch(r"([a-f0-9]{64})  ([A-Za-z0-9_.-]+)", line)
        if not match or match[2] in sums:
            raise ValueError("Malformed or repeated checksum entry")
        sums[match[2]] = match[1]
    if set(sums) != SITE_FILES - {"SHA256SUMS.txt"}:
        raise ValueError("Checksum allowlist mismatch")
    for name, checksum in sums.items():
        if checksum != digest((root / name).read_bytes()):
            raise ValueError("Checksum mismatch: " + name)
    return release


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--expected-html-sha256")
    parser.add_argument("--stage")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    release = verify(root, args.expected_html_sha256)
    if args.stage:
        stage = Path(args.stage).absolute()
        if stage.exists() or stage.is_symlink():
            raise ValueError("Staging destination must not already exist")
        stage.mkdir(parents=True)
        for name in sorted(SITE_FILES):
            shutil.copyfile(root / name, stage / name)
        if {p.name for p in stage.iterdir()} != SITE_FILES:
            raise ValueError("Staged allowlist mismatch")
        for name in SITE_FILES:
            if (stage / name).read_bytes() != (root / name).read_bytes():
                raise ValueError("Staged content changed: " + name)
    print(json.dumps({"result": "PASS", "htmlSha256": release["htmlSha256"], "offlineByteIdentical": True, "siteFiles": sorted(SITE_FILES)}))


if __name__ == "__main__":
    main()
