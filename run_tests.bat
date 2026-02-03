@echo off
REM Run tests with Python's pytest. Usage: run_tests.bat
python -m pytest -q
exit /b %errorlevel%
