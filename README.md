# MySQL UNIQUE KEY Constraint Fix

## Bug Description

The MySQL dialect implementation had a bug where certain valid MySQL DDL statements involving UNIQUE KEY constraints failed to parse or generate correctly.

### Example of Valid MySQL SQL That Previously Failed

```sql
CREATE TABLE foo (
  a BIGINT,
  UNIQUE KEY (b) USING BTREE
)
```

According to MySQL syntax rules, UNIQUE KEY constraints may specify an index type (e.g., `USING BTREE` or `USING HASH`), similar to regular INDEX definitions.

## Observed Issues (Before Fix)

1. **Parser**: The MySQL parser accepted `USING <index_type>` for INDEX, but rejected it for UNIQUE KEY
2. **AST**: The AST representation for UNIQUE constraints did not retain index type information
3. **Generator**: The SQL generator could not emit index type information for UNIQUE constraints

## Fix Strategy

The fix extends the MySQL dialect implementation to fully support optional index type specification for UNIQUE KEY constraints.

### Components Changed

1. **Expression Layer** (`sqlglot/expressions.py`)
   - Extended `UniqueColumnConstraint` to include an `index_type` field
   
2. **Parser Layer** (`sqlglot/dialects/mysql.py`)
   - Added MySQL-specific `_parse_unique()` method that:
     - Matches optional `INDEX` or `KEY` keyword after `UNIQUE`
     - Parses the constraint schema (column list)
     - Optionally parses `USING <index_type>` clause
   - Added `UNIQUE` to MySQL's `CONSTRAINT_PARSERS` dictionary

3. **Generator Layer** (`sqlglot/dialects/mysql.py`)
   - Added MySQL-specific `uniquecolumnconstraint_sql()` method that:
     - Generates `UNIQUE KEY` with optional `USING <index_type>` clause
     - Only emits index type when present in the AST

## Running Tests

### Prerequisites

- Python 3.7 or higher
- pytest (install with `pip install pytest`)

### Running Tests on Windows

#### Using PowerShell
```powershell
.\run_tests.ps1
```

#### Using Command Prompt
```cmd
run_tests.bat
```

#### Using Python Directly
```cmd
python -m pytest tests\ -v
```

### Test Coverage

The tests cover:
- `CREATE TABLE` with `UNIQUE KEY (...) USING BTREE`
- `CREATE TABLE` with `UNIQUE KEY (...) USING HASH`
- `CREATE TABLE` with `UNIQUE KEY (...)` without index type
- Regular `INDEX (...) USING BTREE` (regression coverage)
- `PRIMARY KEY` (regression coverage - should not be affected)
- Round-trip behavior: parse → generate → parse for UNIQUE KEY cases
- Multiple UNIQUE KEY constraints in same table
- Complex table definitions with mixed constraints

## Design Principles

The implementation follows these design principles:

1. **Symmetry**: UNIQUE KEY handling mirrors INDEX handling where applicable
2. **No Special Cases**: Uses existing patterns and abstractions
3. **Backwards Compatibility**: No regressions in other dialects or constraint types
4. **Round-trip Integrity**: SQL parsed and regenerated maintains semantic equivalence
