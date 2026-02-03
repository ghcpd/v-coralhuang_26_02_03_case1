#!/usr/bin/env pwsh
<#
.SYNOPSIS
Run tests for MySQL UNIQUE KEY constraint with USING index type support.

.DESCRIPTION
This script runs the comprehensive test suite with a single command on Windows.
It requires pytest to be installed.

.EXAMPLE
.\run_tests.ps1
#>

# Check if pytest is available
try {
    $output = python -m pytest --version 2>&1
    if ($LASTEXITCODE -ne 0) {
        throw "pytest not found"
    }
} catch {
    Write-Error "Error: pytest is not installed. Install it with: pip install pytest"
    exit 1
}

# Run the test file
python -m pytest test_mysql_unique_constraint.py -v

# Exit with the same code as pytest
exit $LASTEXITCODE
