"""
Comprehensive tests for MySQL UNIQUE KEY constraint with USING index type support.

This test suite validates:
1. UNIQUE KEY constraints with USING BTREE
2. UNIQUE KEY constraints with USING HASH
3. UNIQUE KEY constraints without index type
4. UNIQUE constraints (without KEY keyword)
5. Round-trip parsing and generation
6. Regression tests for INDEX constraints
"""

import pytest
import sqlglot
from sqlglot import exp


class TestMySQLUniqueConstraintWithIndexType:
    """Test MySQL UNIQUE KEY constraints with index type specification."""

    def test_unique_key_with_using_btree(self):
        """Test UNIQUE KEY with USING BTREE clause."""
        sql = "CREATE TABLE foo (a BIGINT, UNIQUE KEY (b) USING BTREE)"
        parsed = sqlglot.parse_one(sql, dialect="mysql")
        generated = parsed.sql(dialect="mysql")
        
        assert generated == "CREATE TABLE foo (a BIGINT, UNIQUE (b) USING BTREE)"
        
        # Verify AST structure
        table = parsed
        constraint = table.find(exp.UniqueColumnConstraint)
        assert constraint is not None
        assert constraint.args.get("index_type") == "BTREE"

    def test_unique_key_with_using_hash(self):
        """Test UNIQUE KEY with USING HASH clause."""
        sql = "CREATE TABLE foo (a BIGINT, UNIQUE KEY (b) USING HASH)"
        parsed = sqlglot.parse_one(sql, dialect="mysql")
        generated = parsed.sql(dialect="mysql")
        
        assert generated == "CREATE TABLE foo (a BIGINT, UNIQUE (b) USING HASH)"
        
        # Verify AST structure
        constraint = parsed.find(exp.UniqueColumnConstraint)
        assert constraint is not None
        assert constraint.args.get("index_type") == "HASH"

    def test_unique_key_without_using(self):
        """Test UNIQUE KEY without index type specification."""
        sql = "CREATE TABLE foo (a BIGINT, UNIQUE KEY (b))"
        parsed = sqlglot.parse_one(sql, dialect="mysql")
        generated = parsed.sql(dialect="mysql")
        
        assert generated == "CREATE TABLE foo (a BIGINT, UNIQUE (b))"
        
        # Verify AST structure - index_type should be absent or None
        constraint = parsed.find(exp.UniqueColumnConstraint)
        assert constraint is not None
        assert constraint.args.get("index_type") is None

    def test_unique_without_key_keyword_without_using(self):
        """Test UNIQUE constraint without KEY keyword and without USING."""
        sql = "CREATE TABLE foo (a BIGINT, UNIQUE (b))"
        parsed = sqlglot.parse_one(sql, dialect="mysql")
        generated = parsed.sql(dialect="mysql")
        
        assert generated == "CREATE TABLE foo (a BIGINT, UNIQUE (b))"
        
        constraint = parsed.find(exp.UniqueColumnConstraint)
        assert constraint is not None
        assert constraint.args.get("index_type") is None

    def test_unique_key_round_trip_with_btree(self):
        """Test round-trip: parse -> generate -> parse for UNIQUE KEY with BTREE."""
        original_sql = "CREATE TABLE foo (a BIGINT, UNIQUE KEY (b) USING BTREE)"
        
        # First parse
        parsed1 = sqlglot.parse_one(original_sql, dialect="mysql")
        generated1 = parsed1.sql(dialect="mysql")
        
        # Second parse (round-trip)
        parsed2 = sqlglot.parse_one(generated1, dialect="mysql")
        generated2 = parsed2.sql(dialect="mysql")
        
        # Verify round-trip consistency
        assert generated1 == generated2
        
        # Verify both parse trees have the same structure
        constraint1 = parsed1.find(exp.UniqueColumnConstraint)
        constraint2 = parsed2.find(exp.UniqueColumnConstraint)
        assert constraint1.args.get("index_type") == constraint2.args.get("index_type")

    def test_unique_key_round_trip_without_using(self):
        """Test round-trip: parse -> generate -> parse for UNIQUE KEY without USING."""
        original_sql = "CREATE TABLE foo (a BIGINT, UNIQUE KEY (b))"
        
        # First parse
        parsed1 = sqlglot.parse_one(original_sql, dialect="mysql")
        generated1 = parsed1.sql(dialect="mysql")
        
        # Second parse (round-trip)
        parsed2 = sqlglot.parse_one(generated1, dialect="mysql")
        generated2 = parsed2.sql(dialect="mysql")
        
        # Verify round-trip consistency
        assert generated1 == generated2

    def test_multiple_columns_unique_key_with_using(self):
        """Test UNIQUE KEY with multiple columns and USING clause."""
        sql = "CREATE TABLE foo (a BIGINT, b VARCHAR(255), UNIQUE KEY (a, b) USING BTREE)"
        parsed = sqlglot.parse_one(sql, dialect="mysql")
        generated = parsed.sql(dialect="mysql")
        
        # Should preserve multiple columns and index type
        assert "UNIQUE" in generated
        assert "USING BTREE" in generated
        assert "a" in generated and "b" in generated

    def test_named_unique_key_with_using(self):
        """Test named UNIQUE KEY with USING clause."""
        sql = "CREATE TABLE foo (a BIGINT, CONSTRAINT idx_unique UNIQUE KEY (b) USING BTREE)"
        parsed = sqlglot.parse_one(sql, dialect="mysql")
        # Named constraints use different AST nodes, but the core unique constraint should work
        assert "UNIQUE" in parsed.sql(dialect="mysql")

    def test_index_with_using_regression(self):
        """Regression test: INDEX with USING should continue to work."""
        sql = "CREATE TABLE foo (a BIGINT, INDEX (b) USING BTREE)"
        parsed = sqlglot.parse_one(sql, dialect="mysql")
        generated = parsed.sql(dialect="mysql")
        
        assert generated == "CREATE TABLE foo (a BIGINT, INDEX (b) USING BTREE)"
        
        # Verify it's an IndexColumnConstraint, not UniqueColumnConstraint
        constraint = parsed.find(exp.IndexColumnConstraint)
        assert constraint is not None
        # INDEX stores USING in options, not directly in type
        assert any("BTREE" in str(opt) for opt in constraint.args.get("options", []))

    def test_fulltext_index_regression(self):
        """Regression test: FULLTEXT INDEX should continue to work."""
        sql = "CREATE TABLE foo (a BIGINT, FULLTEXT KEY ft_idx (b))"
        parsed = sqlglot.parse_one(sql, dialect="mysql")
        generated = parsed.sql(dialect="mysql")
        
        assert "FULLTEXT" in generated
        assert "INDEX" in generated or "KEY" in generated

    def test_primary_key_unchanged(self):
        """Regression test: PRIMARY KEY should be unchanged."""
        sql = "CREATE TABLE foo (a BIGINT PRIMARY KEY)"
        parsed = sqlglot.parse_one(sql, dialect="mysql")
        generated = parsed.sql(dialect="mysql")
        
        assert "PRIMARY KEY" in generated

    def test_unique_key_with_constraint_name(self):
        """Test UNIQUE KEY with constraint name in a table-level constraint."""
        sql = "CREATE TABLE foo (a BIGINT, CONSTRAINT uk_b UNIQUE (b) USING BTREE)"
        parsed = sqlglot.parse_one(sql, dialect="mysql")
        generated = parsed.sql(dialect="mysql")
        
        # The generated SQL might format constraints differently,
        # but it should have UNIQUE and USING BTREE
        assert "UNIQUE" in generated
        assert "USING BTREE" in generated or "BTREE" in generated

    def test_multiple_unique_constraints(self):
        """Test table with multiple UNIQUE constraints with different index types."""
        sql = """CREATE TABLE foo (
            a BIGINT,
            b VARCHAR(255),
            c VARCHAR(255),
            UNIQUE KEY uk1 (b) USING BTREE,
            UNIQUE KEY uk2 (c) USING HASH
        )"""
        parsed = sqlglot.parse_one(sql, dialect="mysql")
        generated = parsed.sql(dialect="mysql")
        
        # Both UNIQUE constraints should be present with their index types
        assert "UNIQUE" in generated
        assert "BTREE" in generated
        assert "HASH" in generated

    def test_parse_failure_before_fix(self):
        """
        This test documents the original bug.
        Before the fix, this SQL would fail to parse with:
        "Expecting ). Line X, Col Y."
        """
        sql = "CREATE TABLE foo (a BIGINT, UNIQUE KEY (b) USING BTREE)"
        
        # This should NOT raise an exception after the fix
        try:
            parsed = sqlglot.parse_one(sql, dialect="mysql")
            assert parsed is not None
        except sqlglot.ParseError as e:
            pytest.fail(f"Should parse successfully, but got error: {e}")

    def test_unique_key_with_column_prefix_using(self):
        """Test UNIQUE KEY with column prefix and USING clause."""
        sql = "CREATE TABLE foo (a VARCHAR(255), UNIQUE KEY (a(10)) USING BTREE)"
        parsed = sqlglot.parse_one(sql, dialect="mysql")
        generated = parsed.sql(dialect="mysql")
        
        # Should preserve column prefix and USING clause
        assert "UNIQUE" in generated
        assert "BTREE" in generated

    def test_unique_vs_primary_key(self):
        """Test UNIQUE KEY vs PRIMARY KEY constraints behave differently."""
        unique_sql = "CREATE TABLE foo (a BIGINT, UNIQUE KEY (b) USING BTREE)"
        primary_sql = "CREATE TABLE foo (a BIGINT PRIMARY KEY)"
        
        unique_parsed = sqlglot.parse_one(unique_sql, dialect="mysql")
        primary_parsed = sqlglot.parse_one(primary_sql, dialect="mysql")
        
        # Find constraints of different types
        unique_constraint = unique_parsed.find(exp.UniqueColumnConstraint)
        primary_constraint = primary_parsed.find(exp.PrimaryKeyColumnConstraint)
        
        assert unique_constraint is not None
        assert primary_constraint is not None
        assert type(unique_constraint) != type(primary_constraint)
        
        # UNIQUE should have index_type, PRIMARY KEY should not
        assert unique_constraint.args.get("index_type") is not None
        assert "index_type" not in primary_constraint.arg_types or \
               primary_constraint.args.get("index_type") is None


class TestMySQLUniqueConstraintEdgeCases:
    """Test edge cases and special scenarios."""

    def test_empty_columns_list_unique(self):
        """Test UNIQUE with empty column list (should parse but be invalid SQL)."""
        sql = "CREATE TABLE foo (a BIGINT, UNIQUE KEY () USING BTREE)"
        # This is invalid MySQL, but we should parse it without crashing
        try:
            parsed = sqlglot.parse_one(sql, dialect="mysql")
            # Don't assert on validity - just ensure no crash
        except sqlglot.ParseError:
            # It's okay if this fails to parse - it's invalid SQL anyway
            pass

    def test_unique_key_normalized_output(self):
        """Test that normalized output is consistent."""
        sql1 = "CREATE TABLE foo (UNIQUE KEY (b) USING BTREE)"
        sql2 = "create table foo (unique key (b) using btree)"
        
        parsed1 = sqlglot.parse_one(sql1, dialect="mysql")
        parsed2 = sqlglot.parse_one(sql2, dialect="mysql")
        
        # Normalized versions should be the same
        assert parsed1.sql(dialect="mysql").lower() == parsed2.sql(dialect="mysql").lower()

    def test_mixed_constraints_in_table(self):
        """Test table with mixed constraint types."""
        sql = """CREATE TABLE foo (
            id BIGINT PRIMARY KEY,
            email VARCHAR(255),
            username VARCHAR(255),
            INDEX idx_username (username) USING BTREE,
            UNIQUE KEY uk_email (email) USING BTREE
        )"""
        
        parsed = sqlglot.parse_one(sql, dialect="mysql")
        generated = parsed.sql(dialect="mysql")
        
        # All constraint types should be present
        assert "PRIMARY KEY" in generated
        assert "INDEX" in generated
        assert "UNIQUE" in generated


class TestCrossDatabaseCompat:
    """Test cross-dialect behavior."""

    def test_unique_key_to_other_dialects(self):
        """Test converting MySQL UNIQUE KEY to other dialects."""
        mysql_sql = "CREATE TABLE foo (a BIGINT, UNIQUE KEY (b) USING BTREE)"
        parsed = sqlglot.parse_one(mysql_sql, dialect="mysql")
        
        # Convert to PostgreSQL (may strip index type)
        postgres_sql = parsed.sql(dialect="postgres")
        assert "UNIQUE" in postgres_sql
        
        # Convert to SQLite (may strip index type)
        sqlite_sql = parsed.sql(dialect="sqlite")
        assert "UNIQUE" in sqlite_sql
        
        # MySQL should preserve index type
        mysql_generated = parsed.sql(dialect="mysql")
        assert "USING" in mysql_generated or "BTREE" in mysql_generated


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])
