@echo off
REM Run tests script for MySQL UNIQUE KEY constraint fix
REM Works on Windows cmd or PowerShell

echo Running MySQL UNIQUE KEY constraint tests...
echo.

REM Run tests using Python unittest
python -m pytest tests\ -v --tb=short

REM Check result and exit with appropriate code
if %ERRORLEVEL% neq 0 (
    echo.
    echo Tests FAILED with exit code %ERRORLEVEL%
    exit /b %ERRORLEVEL%
)

echo.
echo All tests PASSED
exit /b 0
