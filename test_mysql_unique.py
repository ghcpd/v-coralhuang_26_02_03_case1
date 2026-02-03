#!/usr/bin/env python3
"""
Test script for MySQL UNIQUE KEY with index type support.
"""

import sqlglot


def test_unique_key_with_using():
    """Test parsing and generating UNIQUE KEY with USING BTREE."""
    sql = "CREATE TABLE foo (a BIGINT, UNIQUE KEY (b) USING BTREE)"
    parsed = sqlglot.parse(sql, dialect="mysql")[0]
    generated = sqlglot.transpile(str(parsed), read="mysql", write="mysql")[0]
    assert generated == sql, f"Expected {sql}, got {generated}"
    print("✓ UNIQUE KEY with USING BTREE round-trip")


def test_unique_key_without_using():
    """Test parsing and generating UNIQUE KEY without index type."""
    sql = "CREATE TABLE foo (a BIGINT, UNIQUE KEY (b))"
    parsed = sqlglot.parse(sql, dialect="mysql")[0]
    generated = sqlglot.transpile(str(parsed), read="mysql", write="mysql")[0]
    assert generated == sql, f"Expected {sql}, got {generated}"
    print("✓ UNIQUE KEY without USING round-trip")


def test_index_with_using_regression():
    """Test that INDEX with USING still works (regression test)."""
    sql = "CREATE TABLE foo (a BIGINT, INDEX (b) USING BTREE)"
    parsed = sqlglot.parse(sql, dialect="mysql")[0]
    generated = sqlglot.transpile(str(parsed), read="mysql", write="mysql")[0]
    assert generated == sql, f"Expected {sql}, got {generated}"
    print("✓ INDEX with USING BTREE round-trip (regression)")


def test_unique_key_using_hash():
    """Test UNIQUE KEY with USING HASH."""
    sql = "CREATE TABLE foo (a BIGINT, UNIQUE KEY (b) USING HASH)"
    parsed = sqlglot.parse(sql, dialect="mysql")[0]
    generated = sqlglot.transpile(str(parsed), read="mysql", write="mysql")[0]
    assert generated == sql, f"Expected {sql}, got {generated}"
    print("✓ UNIQUE KEY with USING HASH round-trip")


if __name__ == "__main__":
    test_unique_key_with_using()
    test_unique_key_without_using()
    test_index_with_using_regression()
    test_unique_key_using_hash()
    print("All tests passed!")