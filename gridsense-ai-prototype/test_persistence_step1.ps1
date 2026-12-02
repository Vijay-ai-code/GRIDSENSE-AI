$ErrorActionPreference = "Stop"

$uniqueName = "Persistence Probe Scenario " + (Get-Date -Format "yyyyMMdd-HHmmss")
$payload = @{
    scenario_name = $uniqueName
    solar_mw = 420
    wind_mw = 280
    load_mw = 1000
    voltage_pu = 0.992
    frequency_hz = 49.97
    reactive_power_mvar = 120
    renewable_ramp_pct = 4.0
    load_variation_pct = 1.5
} | ConvertTo-Json

Write-Host "Creating prediction scenario: $uniqueName"
$res = Invoke-RestMethod -Uri "http://localhost:4000/api/predictions" -Method Post -Body $payload -ContentType "application/json"
$createdId = $res.data.prediction.id
Write-Host "Prediction created with ID: $createdId"

$res | ConvertTo-Json -Depth 6 | Out-File -FilePath "evidence/persistence_before_restart.json" -Encoding utf8

$allBefore = Invoke-RestMethod -Uri "http://localhost:4000/api/predictions"
$countBefore = $allBefore.count
Write-Host "Total predictions before restart: $countBefore"

$health = Invoke-RestMethod -Uri "http://localhost:4000/api/health"
$storage = $health.services.storage
Write-Host "Storage Mode: $($storage.mode) | isPostgres: $($storage.isPostgres)"

$persistenceLog = @{
    timestamp = (Get-Date).ToString("o")
    mode = $storage.mode
    isPostgres = $storage.isPostgres
    created_id = $createdId
    scenario_name = $uniqueName
    count_before = $countBefore
}

$persistenceLog | ConvertTo-Json | Out-File -FilePath "evidence/persistence_test_log.json" -Encoding utf8
Write-Host "Persistence initial check completed successfully."
