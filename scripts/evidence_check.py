#!/usr/bin/env python3
"""Check a frozen evidence manifest without executing any referenced file."""

import argparse
import csv
import hashlib
import json
import sys
from decimal import Decimal, InvalidOperation, localcontext
from pathlib import Path, PurePosixPath

KINDS = {"data", "code", "log", "output", "figure", "citation", "proof"}
OPS = {"count", "sum", "mean", "min", "max"}
FILE_LIMIT = 64 * 1024 * 1024


def need(condition, label):
    if not condition:
        raise ValueError(label)


def indexed(items, name):
    need(isinstance(items, list) and items, name + ": expected non-empty list")
    out = {}
    for v in items:
        need(isinstance(v, dict), name + ": expected object")
        key = v.get("id")
        need(isinstance(key, str) and key.strip() and key not in out,
             name + ": missing or duplicate id")
        out[key] = v
    return out


def path_under(root, value):
    need(isinstance(value, str) and value and "\\" not in value, "invalid relative path")
    p = PurePosixPath(value)
    need(not p.is_absolute() and ".." not in p.parts, "path escapes package")
    real = root.joinpath(*p.parts).resolve(strict=True)
    need(real.is_relative_to(root) and real.is_file(), "path escapes package or is not a file")
    need(real.stat().st_size <= FILE_LIMIT, "file exceeds local limit")
    return real


def hash_file(p):
    with p.open("rb") as stream:
        digest = hashlib.sha256()
        for chunk in iter(lambda: stream.read(65536), b""):
            digest.update(chunk)
        return digest.hexdigest()


def number(v):
    need(isinstance(v, str) and 0 < len(v) <= 80, "numeric values must be decimal strings")
    x = Decimal(v)
    need(x.is_finite() and len(x.as_tuple().digits) <= 28
         and abs(x.adjusted()) <= 50, "non-finite or oversized decimal")
    return x


def csv_value(p, op, col):
    need(p.suffix.lower() == ".csv" and op in OPS, "CSV or operation not supported")
    need(isinstance(col, str) and col, "missing verified CSV column")
    count = 0
    aggregate = Decimal(0)
    with p.open(encoding="utf-8-sig", newline="") as stream, localcontext() as ctx:
        ctx.prec = 160
        rows = csv.DictReader(stream, strict=True)
        fields = rows.fieldnames
        need(fields and len(fields) == len(set(fields)) and col in fields, "invalid CSV header")
        for row in rows:
            need(None not in row and None not in row.values(), "uneven CSV row")
            x = number(row[col])
            count += 1
            if op in {"sum", "mean"}:
                aggregate += x
            elif op == "min":
                aggregate = x if count == 1 else min(aggregate, x)
            elif op == "max":
                aggregate = x if count == 1 else max(aggregate, x)
        need(count > 0, "no observations")
        if op == "count":
            return Decimal(count)
        return aggregate / count if op == "mean" else aggregate


def check(manifest):
    manifest = manifest.resolve(strict=True)
    root = manifest.parent
    need(manifest.stat().st_size <= FILE_LIMIT, "manifest exceeds local limit")
    m = json.loads(manifest.read_text(encoding="utf-8"))
    need(isinstance(m, dict) and m.get("schema") == "evidence-v1", "unsupported schema")
    files = indexed(m.get("files"), "files")
    claims = indexed(m.get("claims"), "claims")
    paths = {}
    for key, record in files.items():
        need(record.get("kind") in KINDS, key + ": invalid evidence kind")
        p = path_under(root, record.get("path"))
        need(hash_file(p) == record.get("sha256"), key + ": SHA-256 mismatch")
        paths[key] = p
    checks = m.get("checks", [])
    need(isinstance(checks, list), "checks must be a list")
    mapped = {}
    for item in checks:
        need(isinstance(item, dict), "check must be an object")
        claim, file_id = item.get("claim"), item.get("file")
        need(claim in claims and file_id in files and files[file_id]["kind"] == "data",
             "check must name a known claim and data file")
        expected, tolerance = number(item.get("expected")), number(item.get("tolerance", "0"))
        need(tolerance >= 0, "negative tolerance")
        actual = csv_value(paths[file_id], item.get("op"), item.get("column"))
        with localcontext() as ctx:
            ctx.prec = 160
            need(abs(actual - expected) <= tolerance, f"{claim}: recomputed value differs")
        mapped.setdefault(claim, set()).add(file_id)
    count_numeric = 0
    for claim, record in claims.items():
        refs = record.get("evidence")
        need(record.get("verification") in {"numeric", "manual"}
             and isinstance(refs, list) and refs, claim + ": missing scope or evidence")
        seen = set()
        for ref in refs:
            need(isinstance(ref, dict) and ref.get("file") in files, claim + ": unknown evidence id")
            address = ref.get("locator")
            need(isinstance(address, str) and address.strip(), claim + ": missing evidence locator")
            seen.add(ref["file"])
        need(mapped.get(claim, set()) <= seen, claim + ": numerical input not linked to claim")
        if record["verification"] == "numeric":
            need(bool(mapped.get(claim)), claim + ": no supported numeric check")
            count_numeric += 1
    return {"files_hashed": len(files), "claims_linked": len(claims), "checks_run": len(checks),
            "numeric_claims": count_numeric, "manual_only_claims": len(claims) - count_numeric,
            "note": "Local structural/arithmetic checks only; human evidence review is still required."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(check(args.manifest), ensure_ascii=False))
    except (OSError, ValueError, TypeError, RuntimeError, InvalidOperation, csv.Error) as err:
        print("CHECK FAILED: " + str(err), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
