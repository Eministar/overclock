param([switch]$Restore,[switch]$OnlyB)
$ErrorActionPreference='Stop'
Set-Location "$PSScriptRoot/.."
if (Get-Process FXServer* -ErrorAction SilentlyContinue){throw 'stop server first'}
$crt="${env:ProgramFiles(x86)}\Microsoft Visual Studio\2022\BuildTools\VC\Redist\MSVC\14.44.35112\x64\Microsoft.VC143.CRT"
foreach ($id in 'A','B') {
    if ($OnlyB -and $id -eq 'A'){continue}
    foreach ($dll in 'msvcp140.dll','vcruntime140.dll','vcruntime140_1.dll','concrt140.dll') {
        $dst="lab/$id/$dll"
        $bak="lab/native/$id-$dll.original"
        if (!(Test-Path $bak)){Copy-Item $dst $bak}
        if ($Restore){Copy-Item $bak $dst -Force}
        else {Copy-Item "$crt/$dll" $dst -Force}
    }
}
