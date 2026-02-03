"""
Tests for MySQL UNIQUE KEY constraint with optional USING <index_type> clause.

These tests verify:
1. CREATE TABLE with UNIQUE KEY (...) USING BTREE
2. CREATE TABLE with UNIQUE KEY (...) without index type
3. Regular INDEX (...) USING BTREE (regression coverage)
4. Round-trip behavior: parse -> generate -> parse for UNIQUE KEY cases
"""

import unittest
import sqlglot
from sqlglot.dialects.mysql import MySQL


class TestMySQLUniqueKeyConstraint(unittest.TestCase):
    """Test cases for MySQL UNIQUE KEY constraint with optional USING clause."""

    def test_parse_unique_key_with_using_btree(self):
        """Test parsing CREATE TABLE with UNIQUE KEY (...) USING BTREE."""
        sql = """CREATE TABLE foo (
  a BIGINT,
  UNIQUE KEY (b) USING BTREE
)"""
        # Should parse successfully without errors
        result = sqlglot.parse_one(sql, dialect="mysql")
        self.assertIsNotNone(result)
        self.assertEqual(result.key, "create")

    def test_parse_unique_key_with_using_hash(self):
        """Test parsing CREATE TABLE with UNIQUE KEY (...) USING HASH."""
        sql = "CREATE TABLE foo (a INT, UNIQUE KEY (b) USING HASH)"
        result = sqlglot.parse_one(sql, dialect="mysql")
        self.assertIsNotNone(result)
        self.assertEqual(result.key, "create")

    def test_parse_unique_key_without_using(self):
        """Test parsing CREATE TABLE with UNIQUE KEY (...) without index type."""
        sql = "CREATE TABLE foo (a BIGINT, UNIQUE KEY (b))"
        result = sqlglot.parse_one(sql, dialect="mysql")
        self.assertIsNotNone(result)
        self.assertEqual(result.key, "create")

    def test_parse_unique_key_with_name(self):
        """Test parsing UNIQUE KEY with constraint name."""
        sql = "CREATE TABLE foo (a INT, UNIQUE KEY uk_b (b) USING BTREE)"
        result = sqlglot.parse_one(sql, dialect="mysql")
        self.assertIsNotNone(result)
        self.assertEqual(result.key, "create")

    def test_generate_unique_key_with_using_btree(self):
        """Test generating CREATE TABLE with UNIQUE KEY USING BTREE."""
        sql = "CREATE TABLE foo (a BIGINT, UNIQUE KEY (b) USING BTREE)"
        parsed = sqlglot.parse_one(sql, dialect="mysql")
        generated = parsed.sql(dialect="mysql")
        # The generated SQL should contain USING BTREE
        self.assertIn("UNIQUE KEY", generated)
        self.assertIn("USING BTREE", generated)

    def test_generate_unique_key_without_using(self):
        """Test generating CREATE TABLE with UNIQUE KEY without USING."""
        sql = "CREATE TABLE foo (a BIGINT, UNIQUE KEY (b))"
        parsed = sqlglot.parse_one(sql, dialect="mysql")
        generated = parsed.sql(dialect="mysql")
        self.assertIn("UNIQUE KEY", generated)
        # Should not contain USING when not specified
        self.assertNotIn("USING", generated)

    def test_roundtrip_unique_key_using_btree(self):
        """Test round-trip: parse -> generate -> parse for UNIQUE KEY USING BTREE."""
        original_sql = "CREATE TABLE foo (a BIGINT, UNIQUE KEY (b) USING BTREE)"
        
        # Parse
        parsed1 = sqlglot.parse_one(original_sql, dialect="mysql")
        self.assertIsNotNone(parsed1)
        
        # Generate
        generated = parsed1.sql(dialect="mysql")
        
        # Parse again
        parsed2 = sqlglot.parse_one(generated, dialect="mysql")
        self.assertIsNotNone(parsed2)
        
        # Verify structure is preserved
        self.assertEqual(parsed1.key, parsed2.key)

    def test_roundtrip_unique_key_using_hash(self):
        """Test round-trip: parse -> generate -> parse for UNIQUE KEY USING HASH."""
        original_sql = "CREATE TABLE foo (a INT, UNIQUE KEY (col1) USING HASH)"
        
        parsed1 = sqlglot.parse_one(original_sql, dialect="mysql")
        generated = parsed1.sql(dialect="mysql")
        parsed2 = sqlglot.parse_one(generated, dialect="mysql")
        
        self.assertIsNotNone(parsed2)
        self.assertIn("USING HASH", generated)

    def test_roundtrip_unique_key_without_using(self):
        """Test round-trip: parse -> generate -> parse for UNIQUE KEY without USING."""
        original_sql = "CREATE TABLE foo (a BIGINT, UNIQUE KEY (b))"
        
        parsed1 = sqlglot.parse_one(original_sql, dialect="mysql")
        generated = parsed1.sql(dialect="mysql")
        parsed2 = sqlglot.parse_one(generated, dialect="mysql")
        
        self.assertIsNotNone(parsed2)
        self.assertNotIn("USING", generated)

    def test_regression_index_using_btree(self):
        """Regression test: INDEX (...) USING BTREE should still work."""
        sql = "CREATE TABLE foo (a INT, INDEX idx_a (a) USING BTREE)"
        result = sqlglot.parse_one(sql, dialect="mysql")
        self.assertIsNotNone(result)
        self.assertEqual(result.key, "create")

    def test_regression_index_without_using(self):
        """Regression test: INDEX (...) without USING should still work."""
        sql = "CREATE TABLE foo (a INT, INDEX idx_a (a))"
        result = sqlglot.parse_one(sql, dialect="mysql")
        self.assertIsNotNone(result)
        self.assertEqual(result.key, "create")

    def test_regression_primary_key(self):
        """Regression test: PRIMARY KEY should not be affected."""
        sql = "CREATE TABLE foo (a INT, PRIMARY KEY (a))"
        result = sqlglot.parse_one(sql, dialect="mysql")
        self.assertIsNotNone(result)
        generated = result.sql(dialect="mysql")
        self.assertIn("PRIMARY KEY", generated)

    def test_unique_index_alternative_syntax(self):
        """Test UNIQUE INDEX syntax (alternative to UNIQUE KEY)."""
        sql = "CREATE TABLE foo (a INT, UNIQUE INDEX (b) USING BTREE)"
        result = sqlglot.parse_one(sql, dialect="mysql")
        self.assertIsNotNone(result)
        self.assertEqual(result.key, "create")

    def test_multiple_unique_keys(self):
        """Test multiple UNIQUE KEY constraints in same table."""
        sql = """CREATE TABLE foo (
            a INT,
            b VARCHAR(100),
            c INT,
            UNIQUE KEY (a) USING BTREE,
            UNIQUE KEY uk_b (b) USING HASH
        )"""
        result = sqlglot.parse_one(sql, dialect="mysql")
        self.assertIsNotNone(result)
        generated = result.sql(dialect="mysql")
        self.assertIn("USING BTREE", generated)
        self.assertIn("USING HASH", generated)

    def test_unique_key_preserve_index_type_in_ast(self):
        """Test that index_type is preserved in AST for UNIQUE constraints."""
        sql = "CREATE TABLE foo (a INT, UNIQUE KEY (b) USING BTREE)"
        result = sqlglot.parse_one(sql, dialect="mysql")
        
        # Find the UNIQUE constraint in the AST
        from sqlglot import exp
        unique_constraints = list(result.find_all(exp.UniqueColumnConstraint))
        self.assertEqual(len(unique_constraints), 1)
        
        # Check that index_type is set
        unique_constraint = unique_constraints[0]
        index_type = unique_constraint.args.get("index_type")
        self.assertEqual(index_type, "BTREE")


class TestMySQLRoundTripIntegrity(unittest.TestCase):
    """Integration tests for round-trip integrity."""

    def test_complex_table_roundtrip(self):
        """Test round-trip with complex table definition."""
        sql = """CREATE TABLE users (
            id BIGINT AUTO_INCREMENT,
            email VARCHAR(255) NOT NULL,
            username VARCHAR(100),
            created_at DATETIME,
            PRIMARY KEY (id),
            UNIQUE KEY uk_email (email) USING BTREE,
            INDEX idx_username (username) USING BTREE
        )"""
        
        parsed1 = sqlglot.parse_one(sql, dialect="mysql")
        generated = parsed1.sql(dialect="mysql")
        parsed2 = sqlglot.parse_one(generated, dialect="mysql")
        
        self.assertIsNotNone(parsed2)
        self.assertEqual(parsed1.key, parsed2.key)


if __name__ == "__main__":
    unittest.main()
