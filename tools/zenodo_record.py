#!/usr/bin/env python3
"""The external record the corpus cites, kept as a checkable manifest.

`the-fold-void.md` cites Zenodo record 24902804, the preprint *Informational
Foundations of Physics* by Yaoharee Lahtee.  The citation is a pointer, not a
premise: nothing in the Fold is derived from it.  This module keeps the
record's identity as data so the pointer cannot drift silently:

  * the DOI is a Zenodo DOI, and the version DOI differs from the concept DOI;
  * the version, date, licence, creator, and file list are well formed;
  * the camera-ready paper is the first file, as the record says;
  * the README and `the-fold-void.md` carry the DOI and the title;
  * every boundary the note relies on is recorded in the manifest.

`--fetch` compares the manifest with the live Zenodo API.  The offline gate
does not call it, so `check.py` never needs the network.

    python tools/zenodo_record.py
    python tools/zenodo_record.py --json
    python tools/zenodo_record.py --check
    python tools/zenodo_record.py --fetch
    python tools/zenodo_record.py --selftest
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
NOTE = ROOT / "the-fold-void.md"

RECORD = {
    "doi": "10.5281/zenodo.24902804",
    "concept_doi": "10.5281/zenodo.24744005",
    "title": "Informational Foundations of Physics",
    "version": "3.8.1",
    "publication_date": "2026-12-06",
    "resource_type": "Preprint",
    "license": "cc-by-4.0",
    "creator": {
        "name": "Lahtee, Yaoharee",
        "orcid": "0009-0005-3861-0626",
        "affiliation": "Open Civil Science Initiative",
    },
    "files": [
        {
            "key": "IFP_Mother_Equation_Camera_Ready_v1.3.pdf",
            "size": 12636962,
            "md5": "c0dab6b09535b427ec0a0c5abff9e107",
        },
        {
            "key": "IFP_ME_v2.6_lean.pdf",
            "size": 191360,
            "md5": "2233333fd0235ae5105c6443cff8277c",
        },
        {
            "key": "IFP_v3.8.pdf",
            "size": 141480720,
            "md5": "a4849a757819df49a002d4354eea5070",
        },
    ],
    "description_sha256": "ef03161c7bc998b8da9aadb483188e528a8459b486207c81bfb242cc32d4d5a9",
    "boundaries": {
        "finite diagnostics": "the checks are finite arithmetic, not physical observations",
        "not physical observations": "the record says what the embedded checks are not",
        "no independent AI test": "the record does not claim an independent check",
        "AI systems were used as instruments": "the author names the role of the tools",
        "nothing ever disappears": "the Tape is append-only, so the record's zero is neutral",
        "Release HOLD": "the release status is a hold, not a physical release",
    },
}

API = "https://zenodo.org/api/records/24902804"
DOI_URL = f"https://doi.org/{RECORD['doi']}"

DOI_RE = re.compile(r"^10\.5281/zenodo\.(\d+)$")
MD5_RE = re.compile(r"^[0-9a-f]{32}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")
ORCID_RE = re.compile(r"^\d{4}-\d{4}-\d{4}-\d{3}[\dX]$")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def record_errors() -> list[str]:
    """Offline consistency of the manifest itself."""
    errors: list[str] = []
    doi = RECORD["doi"]
    concept = RECORD["concept_doi"]
    match = DOI_RE.match(doi)
    if not match:
        errors.append(f"doi is not a Zenodo version DOI: {doi}")
    if not DOI_RE.match(concept):
        errors.append(f"concept DOI is not a Zenodo DOI: {concept}")
    if doi == concept:
        errors.append("the version DOI and the concept DOI are the same")
    elif match and DOI_RE.match(concept) and int(match.group(1)) <= int(DOI_RE.match(concept).group(1)):
        errors.append("the version DOI does not follow the concept DOI")

    if not VERSION_RE.match(RECORD["version"]):
        errors.append(f"version is not dotted: {RECORD['version']}")
    if not DATE_RE.match(RECORD["publication_date"]):
        errors.append(f"date is not ISO: {RECORD['publication_date']}")
    if RECORD["license"] != "cc-by-4.0":
        errors.append(f"unexpected licence: {RECORD['license']}")
    if RECORD["resource_type"] != "Preprint":
        errors.append(f"unexpected resource type: {RECORD['resource_type']}")

    creator = RECORD["creator"]
    if not creator["name"].strip():
        errors.append("creator name is empty")
    if not ORCID_RE.match(creator["orcid"]):
        errors.append(f"creator ORCID is malformed: {creator['orcid']}")
    if not creator["affiliation"].strip():
        errors.append("creator affiliation is empty")

    files = RECORD["files"]
    if len(files) != 3:
        errors.append(f"expected three files, found {len(files)}")
    if files and not files[0]["key"].startswith("IFP_Mother_Equation_Camera_Ready"):
        errors.append("the camera-ready paper is not the first file")
    for item in files:
        if not item["key"].endswith(".pdf"):
            errors.append(f"not a PDF: {item['key']}")
        if item["size"] <= 0:
            errors.append(f"non-positive size: {item['key']}")
        if not MD5_RE.match(item["md5"]):
            errors.append(f"malformed md5: {item['key']}")
    if len({item["key"] for item in files}) != len(files):
        errors.append("duplicate file name in the manifest")
    total = sum(item["size"] for item in files)
    if total != 154309042:
        errors.append(f"total file size changed: {total}")

    digest = RECORD["description_sha256"]
    if not re.fullmatch(r"[0-9a-f]{64}", digest):
        errors.append("description hash is not sha256")
    if not RECORD["boundaries"]:
        errors.append("no boundaries recorded")
    return errors


def citation_errors() -> list[str]:
    """The two files that cite the record actually carry the pointer."""
    errors: list[str] = []
    for path in (README, NOTE):
        if not path.exists():
            errors.append(f"missing citation file: {path.name}")
            continue
        text = read(path)
        if DOI_URL not in text:
            errors.append(f"{path.name}: DOI URL is not cited")
        if RECORD["title"] not in text:
            errors.append(f"{path.name}: title is not cited")
    return errors


def checks() -> list[tuple[str, bool]]:
    rules: list[tuple[str, bool]] = []
    errors = record_errors() + citation_errors()
    rules.append(("the manifest is internally consistent", not record_errors()))
    rules.append(("README and the void note cite the DOI and title", not citation_errors()))
    rules.append((
        "the camera-ready paper is first and the other two are kept",
        RECORD["files"][0]["key"].endswith("Camera_Ready_v1.3.pdf")
        and RECORD["files"][1]["key"] == "IFP_ME_v2.6_lean.pdf"
        and RECORD["files"][2]["key"] == "IFP_v3.8.pdf",
    ))
    rules.append((
        "the record's boundaries are named, not inferred",
        all(phrase and why for phrase, why in RECORD["boundaries"].items()),
    ))
    if errors:
        rules.append(("no manifest or citation errors", False))
    return rules


def selftest(verbose: bool = True) -> int:
    def say(message: str) -> None:
        if verbose:
            print(message)

    rules = checks()
    for name, condition in rules:
        say(f"  {'ok  ' if condition else 'FAIL'} {name}")
    errors = record_errors() + citation_errors()
    for error in errors:
        say(f"       {error}")
    say(f"selftest: {len(rules)} checks")
    return 0 if all(condition for _, condition in rules) else 1


def live_metadata() -> dict:
    with urllib.request.urlopen(API, timeout=60) as response:
        return json.load(response)


def fetch_errors(live: dict) -> list[str]:
    """Compare the live API record with the manifest."""
    errors: list[str] = []
    metadata = live.get("metadata", {})
    for key in ("title", "version", "publication_date"):
        if metadata.get(key) != RECORD[key]:
            errors.append(f"{key}: live {metadata.get(key)!r} != manifest {RECORD[key]!r}")
    licence = (metadata.get("license") or {}).get("id")
    if licence != RECORD["license"]:
        errors.append(f"license: live {licence!r} != manifest {RECORD['license']!r}")
    creators = metadata.get("creators") or [{}]
    creator = creators[0]
    for key in ("name", "orcid", "affiliation"):
        if creator.get(key) != RECORD["creator"][key]:
            errors.append(
                f"creator {key}: live {creator.get(key)!r} != manifest {RECORD['creator'][key]!r}"
            )

    description = metadata.get("description") or ""
    digest = hashlib.sha256(description.encode("utf-8")).hexdigest()
    if digest != RECORD["description_sha256"]:
        errors.append(
            f"description hash: live {digest} != manifest {RECORD['description_sha256']}"
        )
    for phrase in RECORD["boundaries"]:
        if phrase not in description:
            errors.append(f"boundary phrase absent from the live description: {phrase!r}")

    live_files = [
        {
            "key": item.get("key"),
            "size": item.get("size"),
            "md5": (item.get("checksum") or "").removeprefix("md5:"),
        }
        for item in live.get("files", [])
    ]
    if live_files != RECORD["files"]:
        errors.append("the live file list changed")
        for expected, actual in zip(RECORD["files"], live_files):
            if expected != actual:
                errors.append(f"  manifest {expected}")
                errors.append(f"  live     {actual}")
        if len(live_files) != len(RECORD["files"]):
            errors.append(f"  file count: live {len(live_files)}, manifest {len(RECORD['files'])}")
    return errors


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError):
        pass

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    parser.add_argument("--check", action="store_true", help="offline manifest and citation check")
    parser.add_argument("--fetch", action="store_true", help="compare with the live Zenodo API")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args(argv)

    if args.selftest:
        return selftest()

    if args.fetch:
        try:
            live = live_metadata()
        except Exception as exc:
            print(f"fetch: could not read {API}: {exc}")
            return 2
        errors = fetch_errors(live)
        for error in errors:
            print(f"  FAIL {error}")
        if errors:
            print(f"fetch: {len(errors)} difference(s)")
            return 1
        print("fetch: the live record matches the manifest")
        return 0

    if args.check:
        errors = record_errors() + citation_errors()
        for error in errors:
            print(f"  FAIL {error}")
        if errors:
            print(f"check: {len(errors)} error(s)")
            return 1
        print("check: manifest and citations agree")
        return 0

    if args.json:
        print(json.dumps({
            "schema": "the-fold/external-record/v1",
            "record": RECORD,
            "doi_url": DOI_URL,
            "api": API,
            "citations": {
                path.name: {
                    "doi": DOI_URL in read(path) if path.exists() else False,
                    "title": RECORD["title"] in read(path) if path.exists() else False,
                }
                for path in (README, NOTE)
            },
            "errors": record_errors() + citation_errors(),
        }, indent=2, ensure_ascii=False))
        return 0

    print(f"record: {RECORD['title']}")
    print(f"  creator   {RECORD['creator']['name']} ({RECORD['creator']['orcid']})")
    print(f"  version   {RECORD['version']}  {RECORD['publication_date']}  {RECORD['license']}")
    print(f"  doi       {RECORD['doi']}  (concept {RECORD['concept_doi']})")
    print("  files")
    for item in RECORD["files"]:
        print(f"    {item['key']:<42} {item['size']:>10}  md5:{item['md5']}")
    print("  boundaries")
    for phrase, why in RECORD["boundaries"].items():
        print(f"    {phrase!r}: {why}")
    print(f"  cited by  README.md, the-fold-void.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
