$ErrorActionPreference = "Continue"

$logFile = "C:\Users\vijay\Downloads\GridSense_AI_Prototype\gridsense-ai-prototype\evidence\clean_start_log.txt"
"========================================================" | Out-File -FilePath $logFile -Encoding utf8
"  GridSense AI - Clean Environment Startup & Test Log   " | Out-File -FilePath $logFile -Append -Encoding utf8
"  Executed at: $(Get-Date)"                               | Out-File -FilePath $logFile -Append -Encoding utf8
"  Target Path: gridsense_clean_test"                     | Out-File -FilePath $logFile -Append -Encoding utf8
"========================================================" | Out-File -FilePath $logFile -Append -Encoding utf8

Set-Location "C:\Users\vijay\Downloads\GridSense_AI_Prototype\gridsense_clean_test\ml-service"
"--> Testing Python ML Service in clean directory:" | Out-File -FilePath $logFile -Append -Encoding utf8
$evalOutput = py evaluate_model.py 2>&1 | Out-String
$evalOutput | Out-File -FilePath $logFile -Append -Encoding utf8

"--> Executing test suite runner (py run_tests.py) from clean directory:" | Out-File -FilePath $logFile -Append -Encoding utf8
$testOutput = py run_tests.py 2>&1 | Out-String
$testOutput | Out-File -FilePath $logFile -Append -Encoding utf8

Write-Host "Clean start test execution completed and saved to evidence/clean_start_log.txt."
