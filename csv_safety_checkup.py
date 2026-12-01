"""Heuristic review only: never evaluate, rewrite, or certify input."""
import csv
import io
import re

MAX_BYTES = 5 * 1024 * 1024
MAX_FINDINGS = 1000
FORMULA_PREFIXES = "=+-@＝＋－＠"
NUMBER = re.compile(r"[+-](?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?\Z")

def inspect_csv(data: bytes, delimiter: str = ",") -> dict:
    """Inspect UTF-8 CSV. Row numbers are logical records, including the header.

    Values are deliberately omitted from reports to reduce accidental disclosure.
    Only comma, semicolon, tab and pipe delimiters are accepted.
    """
    if delimiter not in (",", ";", "\t", "|"):
        raise ValueError("Choose a comma, semicolon, tab, or pipe delimiter.")
    if len(data) > MAX_BYTES:
        raise ValueError("File exceeds the 5 MiB limit.")
    text = data.decode("utf-8-sig")
    if "\x00" in text:
        raise ValueError("NUL bytes are unsupported. Export a UTF-8 CSV first.")
    findings = []
    total = 0
    warnings = 0

    def add(code, severity, row, column, message):
        nonlocal total, warnings
        total += 1
        warnings += severity == "warning"
        if len(findings) < MAX_FINDINGS:
            findings.append(dict(code=code, severity=severity, row=row,
                                 column=column, message=message))

    count, width = 0, None
    reader = csv.reader(io.StringIO(text, newline=""), delimiter=delimiter, strict=True)
    try:
        for count, cells in enumerate(reader, 1):
            if not cells:
                add("blank-record", "info", count, None, "Blank record; importers may skip it.")
                continue
            if width is None:
                width = len(cells)
            elif len(cells) != width:
                add("uneven-record", "warning", count, None,
                    f"Expected {width} columns from the first nonempty record; found {len(cells)}.")
            for column, cell in enumerate(cells, 1):
                if not cell:
                    continue
                trimmed = cell.lstrip(" \t\r\n\ufeff")
                if trimmed and trimmed[0] in FORMULA_PREFIXES:
                    numeric = bool(NUMBER.fullmatch(trimmed))
                    add("signed-number" if numeric else "formula-like",
                        "info" if numeric else "warning", count, column,
                        "Signed numeric text; usually legitimate, review importer behavior."
                        if numeric else
                        "Formula-like prefix; review as text before using spreadsheet software.")
                if cell[0] in "\t\r\n":
                    add("leading-control", "warning", count, column,
                        "Leading tab or line break can change spreadsheet interpretation.")
                if any(ord(c) < 32 and c not in "\t\r\n" for c in cell):
                    add("control-character", "warning", count, column,
                        "Contains an unsupported display control character.")
    except csv.Error as exc:
        raise ValueError(f"CSV parsing failed near physical line {reader.line_num}. Check quoting and field size.") from exc
    if width == 1:
        add("single-column", "info", 1, None,
            "One column detected. If unexpected, select the correct delimiter.")
    return dict(schema_version=1, records=count, columns=width or 0,
                delimiter=delimiter, findings=findings, finding_count=total,
                truncated=total > MAX_FINDINGS,
                warning_count=warnings,
                limitation="A clean report is not proof of safety. No formulas were executed.")



"""Command-line interface; no network operations."""
import argparse
import json
import sys
from pathlib import Path

def main(argv=None):
    parser = argparse.ArgumentParser(description="Read-only CSV checkup. Reports never certify safety or compatibility.")
    parser.add_argument("input", type=Path)
    parser.add_argument("--json", action="store_true", help="Print a machine-readable report.")
    parser.add_argument("--output", type=Path, help="Create a NEW UTF-8 report; existing paths are refused.")
    parser.add_argument("--delimiter", choices=[",", ";", "\\t", "|"], default=",")
    args = parser.parse_args(argv)
    try:
        with args.input.open("rb") as source:
            data = source.read(MAX_BYTES + 1)
        report = inspect_csv(data, delimiter="\t" if args.delimiter == "\\t" else args.delimiter)
        if args.json:
            rendered = json.dumps(report, indent=2, ensure_ascii=True)
        else:
            rendered = "CSV checkup\n" + report["limitation"] + "\n"
            rendered += f"Findings: {report['finding_count']}\n"
            for item in report["findings"]:
                position = f"record {item['row']}, column {item['column']}"
                rendered += f"- {item['severity'].upper()} [{item['code']}] {position}: {item['message']}\n"
            if report["truncated"]:
                rendered += "Report display limited to the first 1,000 findings.\n"
        if args.output:
            with args.output.open("x", encoding="utf-8", newline="\n") as destination:
                destination.write(rendered + "\n")
        else:
            print(rendered)
        return 1 if report["warning_count"] else 0
    except (OSError, UnicodeError, ValueError) as exc:
        # Do not echo parser messages or filenames that may contain private data.
        reason = ("Output already exists; choose a new report path." if isinstance(exc, FileExistsError)
                  else "Cannot read/write file or parse supported input. Check path, permissions, encoding, size and format.")
        print(reason, file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())

