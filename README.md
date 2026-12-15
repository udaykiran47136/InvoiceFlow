# InvoiceFlow - Automated Invoice Processing & Data Validation System

Task 1 | Python Developer Internship | Simulated invoice processing

## Objective and workflow
Read the supplied synthetic practice CSV, validate explicit types, write accepted rows to a separate CSV and log rejected rows with source line numbers. No external data or packages are used.

## Setup
Python 3.10+; run from the repository root:

```sh
python parser.py
python validate.py
```

On Windows, use `py` instead of `python` if needed. Optional custom input: `python parser.py tests/invalid.csv outputs/custom`. Nonzero exit status indicates input or row errors (including empty input).

## Assumptions and decisions
- The six columns must match the supplied header in order. IDs and customer codes remain strings; whitespace at field edges is trimmed.
- Dates are calendar dates in YYYY-MM-DD format, quantity is a positive integer, unit price is a finite nonnegative Decimal, and tax rate is a finite Decimal between 0 and 100. Tax is assumed to be a percentage; currency is unspecified. These bounds are project assumptions, not rules explicitly supplied in the dictionary.
- Missing values are rejected, never imputed. Invalid rows are logged and skipped. Original input remains unchanged. CSV output serializes typed values as text; types are enforced in memory.
- The supplied JSON is retained as reference only; CSV is the required input. The empty and invalid fixtures are synthetic derivatives of supplied data. The original validation template is retained separately.

## Results and evidence
`outputs/normal/`: 160 accepted, 0 rejected. `outputs/empty/`: 0 accepted, 0 rejected, EMPTY warning. `outputs/invalid/`: 1 accepted, 3 rejected (invalid quantity, tax out of range, missing column). See `outputs/validation-results.csv` and `outputs/test-run.txt` for executed tests. The normal test also checks all output values against the original and verifies representative in-memory types.

## Limitations
No duplicate detection, tax calculation, currency conversion, database, or production integration. Severe malformed CSV quoting can consume multiple physical lines before detection. Output files are overwritten on each run; use a separate output directory. Logs contain error messages, not full invoice records. Only simulated inputs were tested.

## Demonstration
Run `python validate.py`, inspect the three PASS results, then open `outputs/invalid/parser.log` to see the rejected rows. Review the code and reproduce the results before submitting.
