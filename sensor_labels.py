"""Annotate measurements in a CSV using a positional manifest, without guessing units."""
import argparse
import csv
import json
import shutil
import sys
import tempfile


def annotate(src, dst, manifest):
    reader = csv.reader(src, strict=True)
    writer = csv.writer(dst)
    source = next(reader, None)
    if not source or not isinstance(manifest, list) or len(source) != len(manifest):
        raise ValueError("manifest and CSV must have the same nonzero column count")
    header = []
    for i, entry in enumerate(manifest):
        if not isinstance(entry, dict) or entry.get("header") != source[i]:
            raise ValueError(f"column {i+1}: CSV header differs from manifest")
        name, unit, key = (entry.get(field, "") for field in ("name", "unit", "id"))
        if not all(isinstance(part, str) for part in (name, unit, key)):
            raise ValueError(f"column {i+1}: name, unit and id must be strings")
        label = (name or source[i]).strip()
        if not label:
            raise ValueError(f"column {i+1}: label cannot be empty")
        if unit.strip():
            label += f" [{unit.strip()}]"
        if key.strip():
            label += f" ({key.strip()})"
        header.append(label)
    if len(set(header)) != len(header):
        raise ValueError("resulting headers collide; supply a distinct unit, name or ID")
    writer.writerow(header)
    for row in reader:
        if len(row) != len(header):
            raise ValueError(f"record ending at line {reader.line_num}: wrong number of fields")
        writer.writerow(row)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file")
    parser.add_argument("manifest")
    parser.add_argument("output", help="new CSV file; existing files are not overwritten")
    args = parser.parse_args()
    try:
        with open(args.manifest, encoding="utf-8-sig") as meta:
            manifest = json.load(meta)
        with tempfile.TemporaryFile(mode="w+", encoding="utf-8", newline="") as staged:
            with open(args.csv_file, encoding="utf-8-sig", newline="") as src:
                annotate(src, staged, manifest)
            staged.seek(0)
            with open(args.output, "x", encoding="utf-8", newline="") as out:
                shutil.copyfileobj(staged, out)
    except (ValueError, OSError, csv.Error) as exc:
        print(f"sensor-labels: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
