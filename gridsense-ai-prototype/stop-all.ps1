Write-Host "====================================================" -ForegroundColor Cyan
Write-Host "  GridSense AI - Stopping All Services" -ForegroundColor Cyan
Write-Host "====================================================" -ForegroundColor Cyan

$ports = @(4000, 8000, 8001, 3000)
$stoppedAny = $false

foreach ($port in $ports) {
    try {
        $conns = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
        if ($conns) {
            foreach ($conn in $conns) {
                $pidToKill = $conn.OwningProcess
                if ($pidToKill -and $pidToKill -ne 0) {
                    $proc = Get-Process -Id $pidToKill -ErrorAction SilentlyContinue
                    $procName = if ($proc) { $proc.ProcessName } else { "Process" }
                    Write-Host "Stopping $procName (PID: $pidToKill) on port $port..." -ForegroundColor Yellow
                    Stop-Process -Id $pidToKill -Force -ErrorAction SilentlyContinue
                    $stoppedAny = $true
                }
            }
        } else {
            Write-Host "No active listener on port $port." -ForegroundColor Gray
        }
    } catch {

        $netstatLines = netstat -ano | Select-String ":$port\s+.*LISTENING\s+(\d+)"
        foreach ($match in $netstatLines) {
            if ($match.Line -match "LISTENING\s+(\d+)") {
                $pidToKill = $matches[1]
                Write-Host "Stopping PID $pidToKill on port $port (via netstat)..." -ForegroundColor Yellow
                Stop-Process -Id $pidToKill -Force -ErrorAction SilentlyContinue
                $stoppedAny = $true
            }
        }
    }
}

Write-Host ""
if ($stoppedAny) {
    Write-Host "All GridSense AI services have been stopped." -ForegroundColor Green
} else {
    Write-Host "No running GridSense AI services were found." -ForegroundColor Green
}
