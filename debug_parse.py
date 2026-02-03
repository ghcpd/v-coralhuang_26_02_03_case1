from sqlglot import parse_one
from sqlglot.tokens import Tokenizer

sql = 'CREATE TABLE foo (a BIGINT, UNIQUE KEY (b) USING BTREE)'
print('SQL:', sql)
print('Tokens:')
for t in Tokenizer().tokenize(sql):
    print(t)

try:
    t = parse_one(sql, read='mysql')
    print('\nParsed repr:\n', repr(t))
    print('Args keys:', list(t.args.keys()))
    print('Indexes:', t.args.get('indexes'))
    if t.args.get('indexes'):
        print('First index repr:', repr(t.args['indexes'][0]))
except Exception as e:
    import traceback; traceback.print_exc()
