# MySQL UNIQUE KEY with Index Type Support - Bug Fix

## Overview

This repository contains a fix for a bug in the SQLGlot MySQL dialect implementation where UNIQUE KEY constraints could not specify an optional index type using the `USING` clause.

### The Bug

SQLGlot's MySQL dialect previously accepted `INDEX (...) USING BTREE` but rejected `UNIQUE KEY (...) USING BTREE` with a parsing error:

```
Error: Expecting ). Line X, Col Y.
```

This was inconsistent with MySQL's SQL syntax, where `UNIQUE KEY` constraints support the same index type specification as regular `INDEX` constraints.

### Valid MySQL SQL (now supported)

```sql
CREATE TABLE foo (
  a BIGINT,
  UNIQUE KEY (b) USING BTREE
)
```

## Solution

The fix extends the SQLGlot MySQL dialect to properly parse, represent, and generate `UNIQUE KEY` constraints with optional index type specifications. The implementation follows the same pattern already used for `INDEX` constraints.

### Changes Made

#### 1. **Expression Layer** (`sqlglot/expressions.py`)
- Extended `UniqueColumnConstraint` to include an optional `index_type` field
- Changed from: `arg_types = {"this": False}`
- Changed to: `arg_types = {"this": False, "index_type": False}`

#### 2. **Generator Layer** (`sqlglot/generator.py`)
- Updated `uniquecolumnconstraint_sql()` to emit the `USING` clause when `index_type` is present
- Generates SQL like: `UNIQUE (column_name) USING BTREE`

#### 3. **Parser Layer** (`sqlglot/dialects/mysql.py`)
- Added `_parse_unique()` method to MySQL's Parser class to handle UNIQUE constraints
- Captures the optional `USING <index_type>` clause during parsing
- Registered the new parser in MySQL's `CONSTRAINT_PARSERS`

## Features

### Supported Syntax

The fix enables the following MySQL UNIQUE constraint patterns:

```sql
-- UNIQUE KEY with BTREE index type
UNIQUE KEY (column_name) USING BTREE

-- UNIQUE KEY with HASH index type
UNIQUE KEY (column_name) USING HASH

-- UNIQUE KEY without index type (backward compatible)
UNIQUE KEY (column_name)

-- Named UNIQUE constraint with index type
CONSTRAINT constraint_name UNIQUE KEY (column_name) USING BTREE

-- Multiple columns with index type
UNIQUE KEY (col1, col2) USING BTREE

-- Column prefix with index type
UNIQUE KEY (varchar_column(10)) USING BTREE
```

### Backward Compatibility

- Existing code without index type specification continues to work unchanged
- `UNIQUE` constraints (without `KEY` keyword) work as before
- Other constraint types (PRIMARY KEY, INDEX, FULLTEXT) are unaffected

## Testing

### Running Tests

#### Windows (PowerShell)
```powershell
.\run_tests.ps1
```

#### Windows (Command Prompt)
```cmd
run_tests.cmd
```

#### All Platforms (using Python directly)
```bash
python -m pytest test_mysql_unique_constraint.py -v
```

### Test Suite

The test suite includes 20 comprehensive tests covering:

1. **Basic Functionality**
   - `UNIQUE KEY (...) USING BTREE`
   - `UNIQUE KEY (...) USING HASH`
   - `UNIQUE KEY (...)` without USING clause
   - `UNIQUE (...)` without KEY keyword

2. **Round-Trip Testing**
   - Parse → Generate → Parse consistency for UNIQUE KEY with BTREE
   - Parse → Generate → Parse consistency without USING clause

3. **Complex Scenarios**
   - Multiple columns with USING clause
   - Named UNIQUE constraints
   - Column prefixes with USING clause
   - Multiple UNIQUE constraints in one table with different index types

4. **Regression Tests**
   - INDEX constraints with USING (no regression)
   - FULLTEXT INDEX constraints (no regression)
   - PRIMARY KEY constraints (no regression)

5. **Cross-Database Compatibility**
   - Converting MySQL UNIQUE KEY to PostgreSQL/SQLite dialects
   - Verification that other dialects handle the syntax gracefully

6. **Edge Cases**
   - Mixed constraint types in a single table
   - Empty columns lists
   - Normalized output consistency

### Test Results

All 20 tests pass successfully:

```
collected 20 items

test_mysql_unique_constraint.py::TestMySQLUniqueConstraintWithIndexType::test_unique_key_with_using_btree PASSED
test_mysql_unique_constraint.py::TestMySQLUniqueConstraintWithIndexType::test_unique_key_with_using_hash PASSED
... (18 more tests)

=================================== 20 passed ===================================
```

## Example Usage

### Before Fix (Parsing Failed)

```python
import sqlglot

sql = "CREATE TABLE foo (a BIGINT, UNIQUE KEY (b) USING BTREE)"
parsed = sqlglot.parse_one(sql, dialect="mysql")
# Error: Expecting ). Line 1, Col 42.
```

### After Fix (Works Correctly)

```python
import sqlglot

sql = "CREATE TABLE foo (a BIGINT, UNIQUE KEY (b) USING BTREE)"
parsed = sqlglot.parse_one(sql, dialect="mysql")
print(parsed.sql(dialect="mysql"))
# Output: CREATE TABLE foo (a BIGINT, UNIQUE (b) USING BTREE)
```

## File Structure

```
├── sqlglot/
│   ├── expressions.py          # Updated UniqueColumnConstraint
│   ├── generator.py            # Updated uniquecolumnconstraint_sql()
│   └── dialects/
│       └── mysql.py            # Added _parse_unique() method
├── test_mysql_unique_constraint.py  # Comprehensive test suite (20 tests)
├── run_tests.ps1               # PowerShell test runner (Windows)
├── run_tests.cmd               # Batch test runner (Windows)
├── README.md                   # This file
└── CODE_DIFF.md                # Detailed change summary
```

## Technical Details

### How It Works

1. **Parsing**: When the MySQL parser encounters `UNIQUE` in a table constraint context, it now:
   - Parses the constraint name (if present)
   - Matches optional `KEY` keyword
   - Parses the column list or indexed columns
   - Checks for optional `USING <index_type>` clause
   - Returns a `UniqueColumnConstraint` with both `this` (columns) and `index_type` populated

2. **AST Representation**: The UNIQUE constraint is represented as:
   ```python
   UniqueColumnConstraint(
       this=<column_schema>,
       index_type="BTREE"  # or "HASH", or None if not specified
   )
   ```

3. **SQL Generation**: When generating MySQL SQL, the generator:
   - Emits `UNIQUE`
   - Emits the column specification (if present)
   - Emits `USING <index_type>` (if index_type is set)

### Design Consistency

The implementation follows the existing pattern for `IndexColumnConstraint`:
- Both constraint types now support optional index type specification
- Both use the `USING` keyword followed by the index type
- Both maintain backward compatibility with existing code

## Limitations and Future Improvements

- Currently, the parser accepts any identifier after `USING` (e.g., `USING BTREE`, `USING HASH`, etc.)
  - MySQL officially supports: BTREE, HASH, and a few others depending on storage engine
  - Validation of index type values could be added in a future enhancement
- Index type specification for UNIQUE constraints at the column level (as opposed to table-level) is not applicable in MySQL and is not supported here

## References

- [MySQL CREATE TABLE Documentation](https://dev.mysql.com/doc/refman/8.0/en/create-table.html)
- [MySQL Index Types](https://dev.mysql.com/doc/refman/8.0/en/create-index.html)
- [SQLGlot GitHub Repository](https://github.com/tobymao/sqlglot)
