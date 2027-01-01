$ErrorActionPreference = "Stop"
& $env:OPA_BIN test policies/
if ($LASTEXITCODE -ne 0) { exit 1 }

pytest
if ($LASTEXITCODE -ne 0) { exit 1 }

if (Test-Path audit\audit.jsonl) {
    python scripts\verify_audit.py audit\audit.jsonl
    if ($LASTEXITCODE -ne 0) { exit 1 }
}
Write-Host "TOUTES LES VERIFICATIONS SONT PASSEES"