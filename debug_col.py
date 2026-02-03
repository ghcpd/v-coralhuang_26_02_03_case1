from sqlglot import parse_one
from sqlglot.tokens import Tokenizer
sql = 'CREATE TABLE foo (a BIGINT UNIQUE KEY USING BTREE)'
print('SQL:', sql)
print('Tokens:')
for t in Tokenizer().tokenize(sql):
    print(t)

try:
    t = parse_one(sql, read='mysql')
    print('\nParsed repr:\n', repr(t))
    schemas = list(t.find_all(__import__('sqlglot').expressions.Schema))
    print('Schema expressions:')
    for s in schemas:
        for expr in s.expressions:
            print('-', expr, '->', type(expr))
except Exception as e:
    import traceback; traceback.print_exc()
