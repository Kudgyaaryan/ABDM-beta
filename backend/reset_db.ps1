# Reset Database Script
Write-Host "Stopping any running Python processes..." -ForegroundColor Yellow
Stop-Process -Name python -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2

Write-Host "Deleting old database..." -ForegroundColor Yellow
Remove-Item "C:\Users\aryan\Desktop\Startup\backend\instance\healthcare.db" -Force -ErrorAction SilentlyContinue
Write-Host "Database deleted!" -ForegroundColor Green

Write-Host "`nStarting backend server..." -ForegroundColor Yellow
cd C:\Users\aryan\Desktop\Startup\backend
python app.py
