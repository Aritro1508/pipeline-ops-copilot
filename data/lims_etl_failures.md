# LIMS ETL Failures

## Symptoms: invalid date values
Daily lab sample ingestion job fails with `ValueError: time data '2026-02-30' does not match format '%Y-%m-%d'`. Pipeline exits with status code 1 during the transformation stage.

## Fix: invalid date values
1. Parse dates with `pd.to_datetime(col, errors="coerce")` and flag rows that become `NaT` instead of letting the job crash.
2. Quarantine the flagged rows into the S3 dead-letter bucket (`s3://etl-quarantine/lims/`) and continue the batch.
3. Report the bad sample IDs back to the lab system owner so the source data is corrected.

## Symptoms: non-numeric result values
Job fails with `psycopg2.DataError: invalid input syntax for type numeric: "ND"` or `"<0.05"` during the load stage.

## Fix: non-numeric result values
1. Add a pre-validation regex sanitizer in Python to strip `<` or `>` qualifiers and map `"ND"` or `"QNS"` strings to `None` (`NULL`) while storing raw flags in a separate `result_qualifier` column.
2. Quarantine malformed rows into an S3 dead-letter bucket (`s3://etl-quarantine/lims/`) instead of failing the entire batch.
3. Enforce strict Pandera or Pydantic schema checks before database loading and alert the lab operations team via SNS when quarantine row counts exceed 5%.

## Symptoms: delimiter mismatch in instrument export
Parser fails with `pandas.errors.ParserError: Error tokenizing data. C error: Expected 1 columns, saw 18` after an upstream LIMS vendor update changed the export delimiter from pipe (`|`) to comma (`,`).

## Fix: delimiter mismatch in instrument export
1. Sniff the header line dynamically using `csv.Sniffer().sniff(sample, delimiters="|,")` before passing the separator to `pd.read_csv()`.
2. Validate expected column headers immediately after reading the file and fail fast with a clear alert if required columns are missing.
