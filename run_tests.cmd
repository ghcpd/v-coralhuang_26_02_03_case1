@echo off
REM Run tests for MySQL UNIQUE KEY constraint with USING index type support.
REM This script runs the comprehensive test suite with a single command.

REM Check if pytest is available
python -m pytest --version >nul 2>&1
if errorlevel 1 (
    echo Error: pytest is not installed. Install it with: pip install pytest
    exit /b 1
)

REM Run the test file
python -m pytest test_mysql_unique_constraint.py -v

REM Exit with the same code as pytest
exit /b %ERRORLEVEL%
