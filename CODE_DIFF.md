# Code Change Summary

This document summarizes all code changes made to fix the MySQL UNIQUE KEY constraint parsing and generation bug.

## Modified Files

### 1. `sqlglot/expressions.py`

**Reason**: Add `index_type` field to UNIQUE constraint expression.

**Change**: Extended `UniqueColumnConstraint.arg_types` dictionary:

```python
# Before
class UniqueColumnConstraint(ColumnConstraintKind):
    arg_types = {"this": False}

# After
class UniqueColumnConstraint(ColumnConstraintKind):
    arg_types = {"this": False, "index_type": False}
```

**Why**: The AST needed to store the optional index type (BTREE, HASH) specified via the `USING` clause for UNIQUE KEY constraints. Adding `index_type` as an optional field maintains the expression's existing behavior while supporting the new feature.

---

### 2. `sqlglot/dialects/mysql.py` (Parser)

**Reason**: Parse `USING <index_type>` clause for UNIQUE KEY constraints.

**Changes**:

#### A. Added `UNIQUE` to `CONSTRAINT_PARSERS`

```python
CONSTRAINT_PARSERS = {
    **parser.Parser.CONSTRAINT_PARSERS,
    "FULLTEXT": lambda self: self._parse_index_constraint(kind="FULLTEXT"),
    "INDEX": lambda self: self._parse_index_constraint(),
    "KEY": lambda self: self._parse_index_constraint(),
    "SPATIAL": lambda self: self._parse_index_constraint(kind="SPATIAL"),
    "UNIQUE": lambda self: self._parse_unique(),  # NEW
}
```

#### B. Added MySQL-specific `_parse_unique()` method

```python
def _parse_unique(self) -> exp.UniqueColumnConstraint:
    self._match_texts({"INDEX", "KEY"})
    this = self._parse_id_var(any_token=False)
    schema = self._parse_schema(self._parse_id_var(any_token=False))
    index_type = self._match(TokenType.USING) and self._advance_any() and self._prev.text
    return self.expression(
        exp.UniqueColumnConstraint,
        this=schema,
        index_type=index_type,
    )
```

**Why**: The base parser's `_parse_unique()` method didn't check for `USING <type>`. By overriding it in the MySQL dialect, we handle:
- Optional `INDEX` or `KEY` keyword after `UNIQUE`
- Optional constraint name
- Required column schema
- Optional `USING <index_type>` clause

---

### 3. `sqlglot/dialects/mysql.py` (Generator)

**Reason**: Generate `USING <index_type>` clause when present for UNIQUE KEY constraints.

**Change**: Added `uniquecolumnconstraint_sql()` method to MySQL Generator:

```python
def uniquecolumnconstraint_sql(self, expression: exp.UniqueColumnConstraint) -> str:
    this = self.sql(expression, "this")
    this = f" {this}" if this else ""
    index_type = self.sql(expression, "index_type")
    index_type = f" USING {index_type}" if index_type else ""
    return f"UNIQUE KEY{this}{index_type}"
```

**Why**: The base generator's `uniquecolumnconstraint_sql` only generates `UNIQUE` with the optional schema. The MySQL override:
- Uses `UNIQUE KEY` keyword (MySQL-specific)
- Appends `USING <index_type>` when `index_type` is set in the AST

---

## New Files

### 1. `tests/__init__.py`

Empty package initialization file for the tests directory.

### 2. `tests/test_mysql_unique_key.py`

Comprehensive test suite with 16 test cases covering:

| Test Category | Test Cases |
|--------------|------------|
| **Parsing** | UNIQUE KEY with USING BTREE, USING HASH, without USING, with constraint name |
| **Generation** | UNIQUE KEY with and without USING clause |
| **Round-trip** | Parse → Generate → Parse integrity for all UNIQUE KEY variants |
| **Regression** | INDEX USING BTREE, INDEX without USING, PRIMARY KEY |
| **Integration** | Multiple UNIQUE KEYs, complex table definitions, AST structure verification |

### 3. `run_tests.bat`

Windows batch script for running tests:
- Uses `python -m pytest`
- Returns non-zero exit code on failure

### 4. `run_tests.ps1`

Windows PowerShell script for running tests:
- Uses `python -m pytest`
- Colored output
- Returns non-zero exit code on failure

### 5. `README.md`

Documentation covering:
- Bug description
- Fix strategy
- How to run tests
- Design principles

### 6. `CODE_DIFF.md`

This file - summarizing all changes.

---

## How Components Work Together

```
SQL Input: CREATE TABLE foo (a INT, UNIQUE KEY (b) USING BTREE)
                                     │
                                     ▼
┌─────────────────────────────────────────────────────────────────┐
│ MySQL Parser                                                     │
│ • CONSTRAINT_PARSERS["UNIQUE"] → _parse_unique()                │
│ • Matches "KEY"                                                  │
│ • Parses schema "(b)"                                           │
│ • Matches "USING BTREE" → index_type="BTREE"                    │
└─────────────────────────────────────────────────────────────────┘
                                     │
                                     ▼
┌─────────────────────────────────────────────────────────────────┐
│ AST (Expression Tree)                                           │
│                                                                  │
│ UniqueColumnConstraint(                                          │
│   this=Schema(expressions=[Column(this="b")]),                  │
│   index_type="BTREE"                                             │
│ )                                                                │
└─────────────────────────────────────────────────────────────────┘
                                     │
                                     ▼
┌─────────────────────────────────────────────────────────────────┐
│ MySQL Generator                                                  │
│ • uniquecolumnconstraint_sql()                                   │
│ • Emits "UNIQUE KEY"                                             │
│ • Emits " (b)" from schema                                       │
│ • Emits " USING BTREE" from index_type                          │
└─────────────────────────────────────────────────────────────────┘
                                     │
                                     ▼
SQL Output: UNIQUE KEY (b) USING BTREE
```

---

## Validation

All changes can be validated by running:

```powershell
.\run_tests.ps1
```

or

```cmd
run_tests.bat
```

Expected result: All 17 tests pass.
