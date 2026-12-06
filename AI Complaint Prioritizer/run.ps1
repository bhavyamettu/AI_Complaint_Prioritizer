Write-Host "=====================================================================" -ForegroundColor Cyan
Write-Host "       AI COMPLAINT PRIORITIZER - REPORT. PRIORITIZE. RESOLVE.        " -ForegroundColor Green
Write-Host "=====================================================================" -ForegroundColor Cyan

$python = "python"
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    if (Test-Path "$env:LOCALAPPDATA\Programs\Thonny\python.exe") {
        $python = "$env:LOCALAPPDATA\Programs\Thonny\python.exe"
    }
}

Write-Host "`nLaunching server and opening browser..." -ForegroundColor Yellow
Start-Process "http://127.0.0.1:5000"
& $python app.py
