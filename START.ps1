# Start Backend
Write-Host "Starting Backend Server..." -ForegroundColor Green
cd backend
Start-Process powershell -ArgumentList "-NoExit", "-Command", "python app.py"
Start-Sleep -Seconds 3

# Start HTTP Server
Write-Host "Starting HTTP Server..." -ForegroundColor Green
cd ..
Start-Process powershell -ArgumentList "-NoExit", "-Command", "python -m http.server 8080"
Start-Sleep -Seconds 2

# Open Browser
Write-Host "Opening Browser..." -ForegroundColor Green
Start-Process "http://localhost:8080/files/patient_auth.html"

Write-Host "`nBoth servers started!" -ForegroundColor Cyan
Write-Host "Backend: http://localhost:5000" -ForegroundColor Yellow
Write-Host "Frontend: http://localhost:8080/files/patient_auth.html" -ForegroundColor Yellow
Write-Host "`nPress any key to stop all servers..." -ForegroundColor Red
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

# Stop all Python processes
Stop-Process -Name python -Force -ErrorAction SilentlyContinue
Write-Host "All servers stopped." -ForegroundColor Green
