# SPEC: CSV export of the report

**Status:** draft, open questions resolved 2026-10-06, awaiting owner approval
**Drafted:** 2026-10-06
**Owner:** Francisco Andrades

## Problem

The only output of mini-ledger is the fixed-width text report printed by `make run`.
It is readable but not machine-friendly: it cannot be opened in a spreadsheet or fed to
another tool without re-parsing column widths. Users want the same per-category totals
as a CSV file they can share or import.

## Scope

A new `export` command writes the per-category totals to a CSV file at a path the user
names.

```bash
PYTHONPATH=. python3 -m ledger.cli export totals.csv
PYTHONPATH=. python3 -m ledger.cli export totals.csv --force   # overwrite an existing file
make export                                                     # same, always overwrites totals.csv
make export OUT=reports/july.csv                                # creates reports/ if missing
```

Output for the seeded sample data (with issue #1 still open, see Non-goals):

```csv
category,total
gear,399.98
groceries,107.65
transport,24.00
```

### In scope

- New module `ledger/export.py` holding all export logic. It consumes the
  `dict[str, int]` returned by `totals_by_category` and produces the CSV. It does not
  query the database itself (`ledger/store.py` owns all SQL).
- New CLI subcommand `export <path> [--force]` in `ledger/cli.py`, which only wires
  store, report and export together: read entries, compute totals, write the file,
  print a one-line confirmation, map failures to stderr and exit code 1.
- New Make target `export`, which always passes `--force` so it is re-runnable like
  every other target.
- Tests for `ledger/export.py` and the CLI wiring covering every acceptance criterion
  below.
- README Setup block gains the `make export` line; `.gitignore` gains `totals.csv`.

### Non-goals

- **Issue #1 is not fixed here.** The export serialises whatever `totals_by_category`
  returns. Refund handling is a separate change with its own regression tests. The
  export tests must therefore not assert on refund arithmetic; they feed totals in
  directly or use entries without refunds.
- No raw-entry dump (`id,day,category,amount,kind`). Totals only.
- No TOTAL / grand-total row. Consumers sum the column themselves, and a trailing TOTAL
  row corrupts spreadsheet sums.
- No stdout mode. The path argument is required.
- No change to the text report, `render`, or the `report` command.
- No new dependencies. The stdlib `csv` module is sufficient.
- No currency conversion, date filtering or category filtering.
- No distinct exit codes per failure cause.

## Behaviour

### Public function

```python
def write_totals_csv(totals: dict[str, int], path: str | Path, *, force: bool = False) -> int
```

Writes the CSV to `path` and returns the number of category rows written (header not
counted). Raises `FileExistsError` if `path` exists and `force` is false. Any other
`OSError` from the filesystem propagates unchanged.

### CSV format

| Aspect | Decision |
|---|---|
| Header row | Exactly `category,total`, always present |
| Row order | Sorted by category name, ascending, same as the text report |
| `total` column | Decimal string from `ledger.money.from_cents`, e.g. `12.34`, `-2.50`, `0.00` |
| Quoting | Stdlib `csv.writer` default dialect; a category containing `,` or `"` is quoted correctly |
| Encoding | UTF-8 |
| Line endings | `\n`. Open with `newline=""` and pass `lineterminator="\n"` to `csv.writer` |
| Trailing newline | Yes, after the last row |

### Money

Integer cents everywhere inside `ledger/export.py`. The only conversion is
`from_cents` at the moment a row is written. No `float` literal or `float()` call;
`make lint` must stay clean.

### File handling and errors

Order of operations inside `write_totals_csv`: create missing parent directories,
then check existence, then open for write.

| Situation | Behaviour |
|---|---|
| Path does not exist | File is created; CLI prints `exported N categories to <path>`; exit 0 |
| Parent directory missing | Created with `parents=True, exist_ok=True`, then the file is written; exit 0 |
| Path exists, no `--force` | Nothing is written; `FileExistsError`; CLI prints `error: <path> exists, pass --force to overwrite` to stderr; exit 1 |
| Path exists, `--force` | File is replaced (open with `"w"`); exit 0 |
| Path is a directory | `IsADirectoryError` from `open()`; CLI prints `error: <message>` to stderr; exit 1 |
| Not writable (permissions) | `PermissionError` from `open()`; CLI prints `error: <message>` to stderr; exit 1 |
| Empty ledger | File contains only the header row; exit 0; confirmation says `0 categories` |

The CLI catches `OSError` once (it covers `FileExistsError`, `IsADirectoryError`,
`PermissionError` and `FileNotFoundError`), writes `error: ...` to stderr and exits 1.
The refusal path must not leave a partial file behind, which the order of operations
above guarantees.

## Acceptance criteria

Each criterion maps to at least one test in `tests/test_export.py`. Criteria 1 to 9
exercise `write_totals_csv` directly with a totals dict and `tmp_path`; criteria 10 to
12 exercise the CLI wiring.

1. **Header and rows.** Given totals `{"transport": 2400, "groceries": 10765}`, the
   written file's first line is `category,total` and the following lines are
   `groceries,107.65` then `transport,24.00`, in that order. Return value is `2`.
2. **Decimal formatting via from_cents.** A total of `5` cents is written as `0.05`;
   `-250` is written as `-2.50`; `0` is written as `0.00`.
3. **Sorted by category.** Given totals inserted in the order `b, a, c`, rows appear as
   `a, b, c`.
4. **Quoting.** A category named `food, drink` produces a row that `csv.reader` parses
   back to exactly `["food, drink", "<total>"]`.
5. **Unix line endings.** The raw bytes of the file contain no `\r` and end with a
   single `\n`.
6. **Empty totals.** Given `{}`, the file contains exactly `category,total\n` and the
   function returns `0`.
7. **Refuses to overwrite.** Given a path that already exists and `force=False`, the
   function raises `FileExistsError` and the file's prior content is unchanged.
8. **Force overwrites.** Given the same path and `force=True`, the file is replaced
   with the new CSV.
9. **Creates parent directories.** Given `tmp_path / "a" / "b" / "out.csv"` where
   `a` does not exist, the file is written and the function returns the row count.
10. **CLI wiring.** `python3 -m ledger.cli export <tmp>/out.csv` on a seeded database
    creates the file, prints `exported 3 categories to <tmp>/out.csv`, and exits 0.
    (Test may invoke `main()` with patched `sys.argv` and a `tmp_path` database via
    `DATABASE_URL`.)
11. **CLI refusal.** Running the same command twice without `--force` exits 1 on the
    second run and prints a stderr message that includes the path and `--force`.
12. **CLI force.** Running the same command twice, the second with `--force`, exits 0
    both times.
13. **Lint stays clean.** `make lint` passes with `ledger/export.py` present.
14. **Suite stays green.** `make test` passes; the Stop hook in
    `.claude/hooks/test-gate.sh` enforces this.
15. **No SQL outside store.** `ledger/export.py` does not import `sqlite3` and does
    not contain SQL strings.

## Affected surface

| Path | Change |
|---|---|
| `ledger/export.py` | **New.** `write_totals_csv(totals, path, *, force=False) -> int` as specified above. Imports: `csv`, `pathlib.Path`, `ledger.money.from_cents`. |
| `ledger/cli.py` | Add `export` subparser with positional `path` and `--force`; call store → report → export; print confirmation; catch `OSError`, print `error: ...` to stderr, exit 1. No other logic. |
| `tests/test_export.py` | **New.** One test per acceptance criterion 1 to 12. |
| `Makefile` | Add `OUT ?= totals.csv` and target `export: PYTHONPATH=. python3 -m ledger.cli export $(OUT) --force`; add `export` to `.PHONY`. |
| `.gitignore` | Add `totals.csv`. |
| `README.md` | Add `make export` to the Setup block with a note that it overwrites `$(OUT)`. Table rows for `ledger/export.py` and `export` already exist. |
| `ISSUES.md` | Unchanged. Issue #1 stays open; issue #2 is closed by its own change. |
| `ledger/report.py`, `ledger/store.py`, `ledger/money.py` | Unchanged. |

## Decisions log

Resolved 2026-10-06 in a brainstorming round:

| Question | Decision | Why |
|---|---|---|
| Line endings | `\n` | Matches every other text the repo produces; diffs cleanly; all common readers accept it |
| Missing parent directory | Create it | Owner preference: `make export OUT=reports/x.csv` should just work |
| Exit codes | `1` for every failure | Nobody scripts on distinct codes for a CLI this size |
| Exception type | `FileExistsError` | Stdlib, no new class, one `OSError` catch in the CLI |
| Make target | Yes, `make export`, `OUT ?= totals.csv`, passes `--force` | Make targets must be re-runnable; the bare CLI keeps the safe default |
| Signature | `write_totals_csv(totals, path, *, force=False) -> int`, `path: str \| Path` | Tests use `tmp_path` directly; the function owns the existence check so the refusal is tested where it lives |

## Out of this spec's hands

- Fixing issue #1 (refund sign). Once fixed, the sample export above changes to
  `gear,0.00`; no export code or test should need to change.
- Adding tests to `ledger/report.py` (issue #2).
