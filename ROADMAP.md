# Roadmap

## Next milestone: clearer CSV import diagnostics

- Add fictional UTF-8 fixtures for Excel, LibreOffice, and common research exports. Record the exporter and delimiter; do not claim cross-application safety.
- Add a preview mode that escapes control characters and displays values only after an explicit opt-in. Default reports must continue to omit values.
- Explain delimiter mismatches more clearly without silently changing parser choices.
- Expand tests for locale-specific signed numbers and full-width prefixes; document false positives before changing severity.

## Feedback wanted

Which warning is difficult to interpret? Does the record/column reference identify the field you need to review? Share minimal fictional data only.

## Deferred

Automatic sanitization, executing spreadsheet formulas, telemetry, and safety certification. No universal sanitizer is promised.

## Maintenance

Reproduce a reported problem with synthetic data, add a regression test, make a narrowly scoped fix, and run CI before release. No usage tracking is installed. Do not use fabricated downloads or contribution counts.

