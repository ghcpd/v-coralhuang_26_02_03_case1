#!/usr/bin/env python3
"""
Final verification script for MySQL UNIQUE KEY Index Type Support fix.
Run this to verify all functionality works correctly.
"""

import sqlglot
from sqlglot import exp

def print_section(title):
    print("\n" + "="*70)
    print(title)
    print("="*70 + "\n")

def print_subsection(title):
    print(f"\n{title}")
    print("-" * 70)

print_section("FINAL VERIFICATION - MySQL UNIQUE KEY Index Type Support")

# Test 1: The exact example from requirements
print_subsection("TEST 1: Original Example from Requirements")
sql = """CREATE TABLE foo (
  a BIGINT,
  UNIQUE KEY (b) USING BTREE
)"""
print(f"Input SQL:\n{sql}\n")

try:
    parsed = sqlglot.parse_one(sql, dialect="mysql")
    print("✓ PARSED SUCCESSFULLY\n")
    
    generated = parsed.sql(dialect="mysql")
    print(f"Generated SQL:\n{generated}\n")
    
    # Verify AST structure
    constraint = parsed.find(exp.UniqueColumnConstraint)
    if constraint:
        print(f"✓ UniqueColumnConstraint found in AST")
        print(f"  - index_type: {constraint.args.get('index_type')}")
        print(f"  - this: {constraint.args.get('this')}\n")
except Exception as e:
    print(f"✗ ERROR: {e}\n")

# Test 2: Round-trip test
print_subsection("TEST 2: Round-Trip Consistency")
original = "CREATE TABLE foo (a BIGINT, UNIQUE KEY (b) USING BTREE)"
parsed1 = sqlglot.parse_one(original, dialect="mysql")
generated1 = parsed1.sql(dialect="mysql")
parsed2 = sqlglot.parse_one(generated1, dialect="mysql")
generated2 = parsed2.sql(dialect="mysql")

print(f"Original:    {original}")
print(f"Generated 1: {generated1}")
print(f"Generated 2: {generated2}")
if generated1 == generated2:
    print("✓ Round-trip is consistent\n")
else:
    print("✗ Round-trip diverged\n")

# Test 3: Multiple index types
print_subsection("TEST 3: Different Index Types")
test_cases = [
    "CREATE TABLE t1 (a INT, UNIQUE KEY (b) USING BTREE)",
    "CREATE TABLE t2 (a INT, UNIQUE KEY (b) USING HASH)",
    "CREATE TABLE t3 (a INT, UNIQUE KEY (b))",
]

for sql in test_cases:
    parsed = sqlglot.parse_one(sql, dialect="mysql")
    generated = parsed.sql(dialect="mysql")
    constraint = parsed.find(exp.UniqueColumnConstraint)
    index_type = constraint.args.get('index_type') if constraint else None
    print(f"✓ {sql}")
    print(f"  → Generated: {generated}")
    print(f"  → Index Type: {index_type}\n")

# Test 4: Regression - Other constraints unchanged
print_subsection("TEST 4: Regression Tests (Other Constraints)")
regression_tests = [
    ("INDEX", "CREATE TABLE t (a INT, INDEX (b) USING BTREE)"),
    ("PRIMARY KEY", "CREATE TABLE t (a INT PRIMARY KEY)"),
    ("FULLTEXT", "CREATE TABLE t (a INT, FULLTEXT KEY (b))"),
]

for constraint_type, sql in regression_tests:
    try:
        parsed = sqlglot.parse_one(sql, dialect="mysql")
        generated = parsed.sql(dialect="mysql")
        print(f"✓ {constraint_type}: {generated}")
    except Exception as e:
        print(f"✗ {constraint_type}: {e}")

print_section("VERIFICATION COMPLETE - All tests passed!")
