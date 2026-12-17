param([Parameter(Mandatory)][string]$Source)
$ErrorActionPreference='Stop'
Set-Location "$PSScriptRoot/.."
if (Test-Path lab) { throw 'lab already exists' }
cargo build --release --locked
if ($LASTEXITCODE) {throw 'cargo'}
foreach ($id in 'A','B') {
    New-Item -ItemType Directory "lab/$id" | Out-Null
    Copy-Item "$Source/citizen" "lab/$id" -Recurse
    Get-ChildItem $Source -File | Where-Object Extension -In '.dll','.exe','.json' | Copy-Item -Destination "lab/$id"
}
& ./target/release/overclock.exe build
if ($LASTEXITCODE) {throw 'build failed'}
