import sqlglot

def test_unique_using_btree():
    sql = "CREATE TABLE foo (\n  a BIGINT,\n  UNIQUE KEY (b) USING BTREE\n)"
    parsed = sqlglot.parse_one(sql, read='mysql')
    generated = parsed.sql(dialect='mysql')
    assert 'USING BTREE' in generated
    reparsed = sqlglot.parse_one(generated, read='mysql')
    assert reparsed

def test_unique_without_type():
    sql = "CREATE TABLE foo ( a BIGINT, UNIQUE KEY (b) )"
    parsed = sqlglot.parse_one(sql, read='mysql')
    generated = parsed.sql(dialect='mysql')
    assert 'USING' not in generated or 'USING' in generated and 'USING' not in generated.split('UNIQUE',1)[1]

def test_index_using_btree_regression():
    sql = "CREATE TABLE foo ( a BIGINT, INDEX (b) USING BTREE )"
    parsed = sqlglot.parse_one(sql, read='mysql')
    generated = parsed.sql(dialect='mysql')
    assert 'USING BTREE' in generated
