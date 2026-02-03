@echo off
REM Run the test suite for sqlglot MySQL UNIQUE KEY fix
python test_mysql_unique.py
if %errorlevel% neq 0 exit /b %errorlevel%
echo All tests passed!