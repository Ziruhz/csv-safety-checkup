# CSV Safety Checkup

A planned local-first inspector that helps people review CSV files before opening them in spreadsheet software.

## Status
Planning stage. Documentation only; no working app, security audit, or release yet.

## Who it is for
Volunteers, researchers, and small teams reviewing exported spreadsheets or data received from others.

## Planned first version
- Parse CSV as data without evaluating formulas.
- Flag formula-like cells with row and column references and plain-language explanations.
- Highlight inconsistent row lengths and ambiguous delimiters.
- Show a read-only preview and export a findings report.
- Process files locally without accounts or uploads.

## Limits
A warning is a review aid, not proof of malicious content. A clean report must never be presented as proof that a file is safe. Spreadsheet behavior varies, and legitimate negative numbers and formulas need careful handling. The first version will not automatically sanitize or overwrite files.

## Roadmap
1. Review existing CSV tools and published formula-injection guidance.
2. Document supported formats and detection rules.
3. Build a read-only prototype using a maintained parser.
4. Test quoted fields, multiline cells, encodings, control characters, and benign formula-like values with synthetic data.
5. Seek independent review before making any security-related release claims.

## Contributing
Open an issue with a proposed use case or a minimal fictional example. Do not attach personal records, customer exports, credentials, or confidential files. No adoption or impact claims are made at this stage.

## License
MIT. See LICENSE.
