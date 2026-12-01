# CSV Safety Checkup

Review CSV exports before opening them in spreadsheet software. A local, read-only Python command-line tool with plain-language findings.

## Status

Version 0.1.0: experimental first implementation. Source installation is supported; no package-registry release is published. There is no independent security audit, adoption claim, or standards-certification claim.

## Install and try

Requires Python 3.10 or newer. In an isolated Python environment:

```sh
git clone https://github.com/Ziruhz/csv-safety-checkup.git
cd csv-safety-checkup
python -m pip install .
python -m csv_safety_checkup review.csv
```

The fictional example intentionally produces a warning and exit code 1.

```sh
python -m csv_safety_checkup review.csv --json --output report.json
```

The output must be a new file. Existing files, including the input, are never overwritten.

For semicolon-separated files, add `--delimiter ";"`; use `--delimiter "\t"` for tabs. Comma is the default. Pipe is also supported.

## What it checks

Formula-like prefixes (including full-width variants and prefixes after leading whitespace), leading controls, other display controls, inconsistent row lengths, and single-column imports. Signed numeric values are informational rather than automatic security warnings.

Reports contain positions, finding codes, and explanations. They omit cell values and header contents. Metadata such as counts and positions remains; review reports before sharing.

## Limits

Heuristic review only; not antivirus or proof of safety. Spreadsheet interpretation differs by application and locale. No automatic sanitization, formula execution, encoding conversion, or delimiter guessing. Record numbers include the header and count multiline quoted cells as one record. The standard parser's default field-size limit applies (typically 128 KiB).

Inputs must be UTF-8 (a UTF-8 BOM is accepted), at most 5 MiB. Only the first 1,000 findings are displayed, but total findings and warning counts include all detected findings. A clean report is not a guarantee.

## Exit codes

- 0: inspection completed with no warnings (informational findings may remain).
- 1: inspection completed with warnings.
- 2: input, parsing, or output error; inspection did not complete.

The tool makes no network requests. Installing dependencies requires internet access. Files are read into memory; nothing is uploaded or automatically modified.

## Python API

```python
from csv_safety_checkup import inspect_csv

from pathlib import Path
report = inspect_csv(Path("review.csv").read_bytes())
```

Reports have `schema_version: 1`. This is an experimental API; review release notes before upgrading.

## Test

```sh
python -m unittest discover -s . -v
```

Tests cover synthetic valid and malformed inputs, privacy-conscious reporting, and output overwrite prevention. The initial suite passed locally and in GitHub Actions on Windows and Linux with Python 3.10 and 3.14. See the Actions tab for results on later commits.

## Contribute

See [CONTRIBUTING.md](CONTRIBUTING.md). Helpful next work: compatibility fixtures using fictional data, clearer error explanations, and feedback from people who regularly import these files. Open an issue before substantial changes. No private files, invented usage metrics, or artificial contributions.

## Prior art and references

- [OWASP CSV Injection](https://owasp.org/www-community/attacks/CSV_Injection): threat background and application-specific limitations.
- [Python csv module](https://docs.python.org/3/library/csv.html): parser used by this project.

## License

MIT. See [LICENSE](LICENSE).

## Project documents

- [Release notes](CHANGELOG.md)
- [Roadmap and feedback](ROADMAP.md)
- [Security and privacy](SECURITY.md)
