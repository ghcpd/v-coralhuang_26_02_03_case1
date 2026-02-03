# Run tests script for MySQL UNIQUE KEY constraint fix
# Works on Windows PowerShell

Write-Host "Running MySQL UNIQUE KEY constraint tests..." -ForegroundColor Cyan
Write-Host ""

# Run tests using Python pytest
python -m pytest tests\ -v --tb=short

# Check result and exit with appropriate code
if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "Tests FAILED with exit code $LASTEXITCODE" -ForegroundColor Red
    exit $LASTEXITCODE
}

Write-Host ""
Write-Host "All tests PASSED" -ForegroundColor Green
exit 0
