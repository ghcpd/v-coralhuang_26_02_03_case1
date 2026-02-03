# MySQL UNIQUE KEY USING <index_type> Fix

✅ Summary

- Problem: The MySQL dialect did not accept an optional `USING <index_type>` clause on `UNIQUE KEY` constraints in some contexts (table-level and column-level), and index type information was not preserved in the AST or emitted by the generator.
- Fix: Parser, expression classes, and generator were updated so that `UNIQUE KEY` supports an optional index type (e.g. `USING BTREE`) and the information is preserved and emitted.

🔧 What changed (high level)

- Parser (`parser.py`)
  - `CREATE TABLE` index parsing now accepts the `KEY` token as a synonym for `INDEX` and parses `USING` whether it appears before or after the column list.

- MySQL dialect (`dialects/mysql.py`)
  - Added `_parse_unique` that mirrors index constraint parsing and captures `USING <type>` and index options for `UNIQUE KEY` constraints.

- AST / Expressions (`expressions.py`)
  - `UniqueColumnConstraint` now stores `index_type` (clear name) and preserves `type` for backward compatibility. Also supports `schema`, `options` similar to `IndexColumnConstraint`.

- Generator (`generator.py`)
  - `uniquecolumnconstraint_sql` now emits index type via `USING <type>` and supports options when present.

- Tests (`tests/test_mysql_unique_constraints.py`)
  - Added tests covering parsing, generation, and round-trip behavior for `UNIQUE KEY ... USING BTREE`, without index type, and regression test for `INDEX ... USING BTREE`.

🧪 Running tests (Windows)

- One-click: run the batch script `run_tests.bat` in PowerShell or CMD.
- Python invocation: `python run_tests` (or `python -m pytest` directly).

Everything is designed to run offline and not depend on any external database.
