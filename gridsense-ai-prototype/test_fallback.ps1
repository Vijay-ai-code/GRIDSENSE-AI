$payload = @{
    scenario_name = "Real Fallback Verification Run"
    solar_mw = 400
    wind_mw = 300
    load_mw = 1000
    voltage_pu = 1.00
    frequency_hz = 50.00
    reactive_power_mvar = 100
    renewable_ramp_pct = 5.0
    load_variation_pct = 2.0
} | ConvertTo-Json

try {
    $res = Invoke-RestMethod -Uri "http://localhost:4000/api/predictions" -Method Post -Body $payload -ContentType "application/json"
    $res | ConvertTo-Json -Depth 6 | Out-File -FilePath "evidence/fallback_api_output.json" -Encoding utf8
    Write-Host "SUCCESS: Fallback prediction returned status:"
    $res.data.prediction | ConvertTo-Json
} catch {
    Write-Host "ERROR: $_"
}
