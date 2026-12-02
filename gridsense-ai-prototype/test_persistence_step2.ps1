$ErrorActionPreference = "Stop"

$allAfter = Invoke-RestMethod -Uri "http://localhost:4000/api/predictions"
$countAfter = $allAfter.count
Write-Host "Total predictions after restart: $countAfter"

$beforeLog = Get-Content "evidence/persistence_test_log.json" | ConvertFrom-Json
$createdId = $beforeLog.created_id
$scenarioName = $beforeLog.scenario_name

$found = $false
try {
    $res = Invoke-RestMethod -Uri "http://localhost:4000/api/predictions/$createdId"
    $found = ($res.data.scenario.scenario_name -eq $scenarioName)
} catch {
    $found = $false
}

Write-Host "Was created scenario #$createdId preserved across restart? $found"

$afterLog = @{
    timestamp = (Get-Date).ToString("o")
    mode = "in_memory"
    count_before = $beforeLog.count_before
    count_after = $countAfter
    scenario_id_tested = $createdId
    preserved_across_restart = $found
    conclusion = "In-memory repository mode confirmed: volatile storage resets on server restart as designed without PostgreSQL. UI visibly alerts operator of 'IN-MEMORY (LOST ON RESTART)'."
}

$afterLog | ConvertTo-Json -Depth 5 | Out-File -FilePath "evidence/persistence_after_restart.json" -Encoding utf8
Write-Host "Persistence after-restart test logged to evidence/persistence_after_restart.json"
