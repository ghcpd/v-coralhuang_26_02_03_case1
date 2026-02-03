# Code Change Summary: UNIQUE KEY index type support (MySQL dialect)

Files modified

- sqlglot/parser.py
  - Allow `KEY` token as synonym for `INDEX` when parsing table indexes.
  - Accept `USING <index_type>` both before and after column lists for index definitions.
  - Rationale: MySQL permits `USING` to appear in both positions and uses `KEY` as an alias for `INDEX`.

- sqlglot/dialects/mysql.py
  - Added `_parse_unique` to parse `UNIQUE KEY` column/table constraints and to capture index type and index options (e.g., `USING BTREE`, `KEY_BLOCK_SIZE`, `VISIBLE/INVISIBLE`).
  - Rationale: previously `UNIQUE` used a simpler parser that didn't accept index options.

- sqlglot/expressions.py
  - Extended `UniqueColumnConstraint` to include `index_type` (preferred name) and `type` (backwards compatibility), `schema`, `options`, and `kind` to mirror `IndexColumnConstraint`.
  - Rationale: store index type and options in AST for generator and round-trips.

- sqlglot/generator.py
  - Updated `uniquecolumnconstraint_sql` to emit `USING <type>` and any index `options` as part of the generated DDL (uses `UNIQUE KEY` syntax).
  - Rationale: ensure generation includes index type when present.

- tests/test_mysql_unique_constraints.py
  - New tests
    * Table-level `UNIQUE KEY (b) USING BTREE`
    * Table-level `UNIQUE KEY (b)` (without index type)
    * Table-level `INDEX (b) USING BTREE` (regression)
    * Round-trip parse->generate->parse for `UNIQUE KEY ... USING BTREE`
    * Column-level `a BIGINT UNIQUE KEY USING BTREE` tests UniqueColumnConstraint parsing + generation

- run_tests / run_tests.bat
  - Added convenient one-click test runner that invokes `python -m pytest` and returns a non-zero exit code on failures.

How the pieces work together

- Parser: recognizes `UNIQUE KEY` and reads optional `USING <index_type>` and options into the AST node.
- AST: `UniqueColumnConstraint` now stores `index_type`/`type` and `options`, making index kind information available for generation.
- Generator: `uniquecolumnconstraint_sql` emits `USING <index_type>` (if present) and any options.
- Tests: Verify that parsing succeeds for `UNIQUE KEY` with/without `USING`, that `INDEX` regression continues to work, and that the round-trip preserves index type information.
