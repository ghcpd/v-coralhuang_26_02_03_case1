# MySQL UNIQUE KEY Index Type Support Fix

## Bug Description

There was a bug in the MySQL dialect implementation where certain valid MySQL DDL statements involving UNIQUE KEY constraints failed to parse or generate correctly.

Example of valid MySQL SQL that previously failed:
```sql
CREATE TABLE foo (
  a BIGINT,
  UNIQUE KEY (b) USING BTREE
)
```

According to MySQL syntax rules, UNIQUE KEY constraints may specify an index type (e.g. USING BTREE or USING HASH), similar to regular INDEX definitions.

## Issues Observed

- The MySQL parser accepted "USING <index_type>" for INDEX, but rejected it for UNIQUE KEY
- The AST representation for UNIQUE constraints did not retain index type information
- The SQL generator could not emit index type information for UNIQUE constraints

## Fix Strategy

The fix involved extending the MySQL dialect implementation to fully support optional index type specification for UNIQUE KEY constraints, maintaining symmetry with INDEX handling.

### Changes Made

1. **AST Layer** (`sqlglot/expressions.py`):
   - Extended `UniqueColumnConstraint` to include a `type` field for storing index type information

2. **Parser Layer** (`sqlglot/parser.py`):
   - Updated `_parse_unique()` to parse an optional "USING <index_type>" clause after the column list

3. **Generator Layer** (`sqlglot/generator.py` and `sqlglot/dialects/mysql.py`):
   - Updated base `uniquecolumnconstraint_sql()` to emit index type if present
   - Added MySQL-specific `uniquecolumnconstraint_sql()` to generate "UNIQUE KEY" syntax

## Testing

To run the tests on Windows, execute the `run_tests.bat` script from the repository root:

```cmd
run_tests.bat
```

This will run the test suite and report success or failure. The tests cover:
- CREATE TABLE with UNIQUE KEY (...) USING BTREE
- CREATE TABLE with UNIQUE KEY (...) without index type
- Regular INDEX (...) USING BTREE (regression coverage)
- Round-trip behavior: parse -> generate -> parse for UNIQUE KEY cases

All tests run offline and do not depend on an external database.