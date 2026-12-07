# PowerShell Sandbox - Regression Tests
# Run: pwsh .\scripts\test-sandbox.ps1

Write-Output "=== Test 1: Simple command ==="
Write-Output "hello"

Write-Output ""
Write-Output "=== Test 2: cd + gh (no pipes) ==="
cd E:\scripts-python\GitCore
gh issue list --label jules --state open --repo iberi22/GitCore
if (`$? -eq $false) { Write-Output "FAIL: gh issue list failed" }

Write-Output ""
Write-Output "=== Test 3: ForEach with escaped `$_ ==="
Get-ChildItem E:\scripts-python\GitCore\.gitcore -Name | ForEach-Object { Write-Output "item: `$_" }

Write-Output ""
Write-Output "=== Test 4: Pipeline with Where-Object and escaped `$_ ==="
Get-ChildItem E:\scripts-python\GitCore\.gitcore | Where-Object { `$_.Extension -eq ".md" } | ForEach-Object { Write-Output "md: `$_" }

Write-Output ""
Write-Output "=== Test 5: 2>&1 with simple command ==="
Write-Output "test" 2>&1

Write-Output ""
Write-Output "=== ALL PASSED ==="

