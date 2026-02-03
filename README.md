# MySQL UNIQUE KEY index type support

Bug: MySQL UNIQUE KEY constraints with optional index type (e.g. USING BTREE) were not parsed/generated correctly.

Fix: Updated MySQL dialect parser to accept `UNIQUE KEY ... USING <index_type>`, preserved index type in AST, and generator emits `USING <index_type>` for UNIQUE constraints.

Running tests on Windows:

1. Open PowerShell or cmd
2. Run: `run_tests.cmd`
