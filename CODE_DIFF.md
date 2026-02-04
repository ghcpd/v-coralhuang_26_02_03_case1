Modified files:

- sqlglot/dialects/mysql.py
  - Added support for parsing `UNIQUE KEY` as an index constraint by mapping UNIQUE to the index constraint parser and allowing optional `USING <index_type>` parsing. Added UNIQUE to unnamed schema constraints.
  - Adjusted parsing logic to accept `UNIQUE KEY` and capture index type into the AST via the `type` field.

- sqlglot/expressions.py
  - Extended `UniqueColumnConstraint` arg_types to include `type` and `options` consistent with `IndexColumnConstraint`.

- sqlglot/generator.py
  - Updated `uniquecolumnconstraint_sql` to emit optional `USING <index_type>` and any options.

- tests/test_mysql_unique_index.py
  - Added tests covering UNIQUE KEY with and without index type, index regression, and round-trip parse/generate/parse behavior.

Design:
- Parser: reuse existing index parsing logic (`_parse_index_constraint`) for UNIQUE by passing kind='UNIQUE'. This preserves symmetry and avoids hacks.
- AST: store index type in the `type` arg on index/unique constraint expressions.
- Generator: emit `USING <index_type>` when present for UNIQUE constraints.

Tests:
- Validate parsing and generation of `UNIQUE KEY (...) USING BTREE` and `UNIQUE KEY (...)` and regression for `INDEX (...) USING BTREE`.

Run tests:
- `run_tests.cmd` (Windows)
