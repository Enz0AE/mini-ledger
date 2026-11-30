# SPEC — CSV export for the report

## What to build

A `ledger export <path>` command that writes the per-category totals to a CSV
file. The writing logic lives in `ledger/export.py` as
`export_totals(totals: dict[str, int], path: str)`; `cli.py` only wires the
command to it. Totals are whatever `report.totals_by_category` returns —
this feature does not touch issue #1.

## What NOT to build

- No new dependencies — stdlib `csv` only.
- No changes to `store.py` or the schema.
- No report formatting changes; the text report stays as is.

## Acceptance criteria

1. Exporting an **empty ledger** yields a file with **only the header row**
   (`category,total`).
2. One row per category, **sorted alphabetically**, after the header.
3. Amounts are formatted with `money.from_cents` — the CSV shows the same
   numbers as the text report.

## Done looks like

`make test` green, including `tests/test_export.py` — one test per criterion,
written from this spec.
