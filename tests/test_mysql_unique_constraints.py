import sqlglot
from sqlglot import parse_one, exp


def _indexes_from_create(sql: str):
    tree = parse_one(sql, read="mysql")
    # CREATE table expression
    assert isinstance(tree, exp.Create)
    # Search schema for index-like constraints
    schema = tree.find_all(exp.Schema)
    # take first schema if present
    schema = next(schema, None)
    items = list(schema.find_all(exp.Index)) if schema else []
    # Also check for index-like column constraint types
    items += list(schema.find_all(exp.IndexColumnConstraint)) if schema else []
    items += list(schema.find_all(exp.UniqueColumnConstraint)) if schema else []
    return tree, items


def test_table_level_unique_using_btree():
    sql = "CREATE TABLE foo (a BIGINT, UNIQUE KEY (b) USING BTREE)"
    tree, indexes = _indexes_from_create(sql)

    assert len(indexes) == 1
    idx = indexes[0]
    # Can be parsed either as an Index, IndexColumnConstraint or UniqueColumnConstraint
    assert isinstance(idx, (exp.Index, exp.IndexColumnConstraint, exp.UniqueColumnConstraint))

    if isinstance(idx, exp.Index):
        assert idx.args.get("unique") is True
        using = idx.args.get("using")
        assert using is not None
        assert "BTREE" in sqlglot.generator.Generator().sql(using).upper()
    elif isinstance(idx, exp.IndexColumnConstraint):
        # IndexColumnConstraint may store using as the `type` arg or inside `options`
        type_ = idx.args.get("type")
        if type_:
            assert type_.upper() == "BTREE"
        else:
            # check options
            opts = idx.args.get("options") or []
            assert any(o.args.get("using") and o.args.get("using").upper() == "BTREE" for o in opts)
    else:
        # UniqueColumnConstraint stores the type under `index_type` (or legacy `type`)
        itype = idx.args.get("index_type") or idx.args.get("type")
        assert itype and itype.upper() == "BTREE"


def test_table_level_unique_without_index_type():
    sql = "CREATE TABLE foo (a BIGINT, UNIQUE KEY (b))"
    tree, indexes = _indexes_from_create(sql)

    assert len(indexes) == 1
    idx = indexes[0]
    if isinstance(idx, exp.Index):
        assert idx.args.get("unique") is True
        assert idx.args.get("using") is None
    else:
        # UniqueColumnConstraint implies unique with no index_type
        assert isinstance(idx, exp.UniqueColumnConstraint)
        assert idx.args.get("index_type") is None


def test_table_level_index_using_btree_regression():
    sql = "CREATE TABLE foo (a BIGINT, INDEX (b) USING BTREE)"
    tree, indexes = _indexes_from_create(sql)

    assert len(indexes) == 1
    idx = indexes[0]
    # For an INDEX constraint the using/type may be stored directly or within options
    if isinstance(idx, exp.Index):
        assert idx.args.get("unique") is False or idx.args.get("unique") is None
        using = idx.args.get("using")
        assert using is not None
        assert "BTREE" in sqlglot.generator.Generator().sql(using).upper()
    elif isinstance(idx, exp.IndexColumnConstraint):
        type_ = idx.args.get("type")
        if type_:
            assert type_.upper() == "BTREE"
        else:
            opts = idx.args.get("options") or []
            assert any(o.args.get("using") and o.args.get("using").upper() == "BTREE" for o in opts)
    else:
        # UniqueColumnConstraint without an index type is acceptable here
        assert isinstance(idx, exp.UniqueColumnConstraint)
        assert idx.args.get("index_type") is None


def test_round_trip_unique_key():
    sql = "CREATE TABLE foo (a BIGINT, UNIQUE KEY (b) USING BTREE)"
    tree = parse_one(sql, read="mysql")
    generated = tree.sql(dialect="mysql")

    reparsed = parse_one(generated, read="mysql")
    # Look in the schema for index-like constraints rather than top-level create indexes
    _, indexes = _indexes_from_create(generated)
    assert len(indexes) == 1
    idx = indexes[0]
    # Validate that the round-tripped constraint preserved the index type
    if isinstance(idx, exp.Index):
        assert idx.args.get("unique") is True
        using = idx.args.get("using")
        assert using is not None
        assert "BTREE" in sqlglot.generator.Generator().sql(using).upper()
    elif isinstance(idx, exp.IndexColumnConstraint):
        type_ = idx.args.get("type")
        if type_:
            assert type_.upper() == "BTREE"
        else:
            opts = idx.args.get("options") or []
            assert any(o.args.get("using") and o.args.get("using").upper() == "BTREE" for o in opts)
    else:
        itype = idx.args.get("index_type") or idx.args.get("type")
        assert itype and itype.upper() == "BTREE"


def test_column_level_unique_key_with_index_type():
    sql = "CREATE TABLE foo (a BIGINT UNIQUE KEY USING BTREE)"
    tree = parse_one(sql, read="mysql")

    # Column 'a' should have constraints and one of them should be UniqueColumnConstraint
    # Find the column definition for 'a'
    cols = list(tree.find_all(exp.ColumnDef))
    assert cols, "No column definitions found"
    column = cols[0]
    # Find UniqueColumnConstraint either directly or nested inside a ColumnConstraint wrapper
    constraints_raw = column.args.get("constraints", [])
    constraints = []
    for c in constraints_raw:
        if isinstance(c, exp.UniqueColumnConstraint):
            constraints.append(c)
        elif isinstance(c, exp.ColumnConstraint) and isinstance(c.args.get("kind"), exp.UniqueColumnConstraint):
            constraints.append(c.args.get("kind"))

    assert len(constraints) == 1
    uc = constraints[0]
    assert (uc.args.get("index_type") or uc.args.get("type")).upper() == "BTREE"

    # Generator should emit USING BTREE
    sql_out = tree.sql(dialect="mysql")
    assert "USING BTREE" in sql_out.upper()
