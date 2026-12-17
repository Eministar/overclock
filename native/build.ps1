$ErrorActionPreference='Stop'
Set-Location "$PSScriptRoot/../upstream"
if ((git rev-parse HEAD) -ne 'fc00247b5cc973ea00d5bea29e7cbfe9de9f6c68') {throw 'wrong revision'}
git apply --reverse --check ../native/dispatch.patch 2>$null
if ($LASTEXITCODE) {git apply ../native/dispatch.patch; if ($LASTEXITCODE){throw 'patch'}}
$env:PYTHONPATH=(Resolve-Path code/tools/idl/deps).Path
& ./code/prebuild_udis86.cmd
& ./code/tools/fxd/gen.ps1 -Game server
if ($LASTEXITCODE){throw 'premake'}
$msbuild="${env:ProgramFiles(x86)}\Microsoft Visual Studio\2022\BuildTools\MSBuild\Current\Bin\MSBuild.exe"
$dir='../lab/native'
New-Item -ItemType Directory -Force $dir | Out-Null
function Build-ResourceCore([string]$id) {
    & $msbuild code/build/server/windows/citizen-resources-core.vcxproj /t:Build /p:Configuration=Release /p:Platform=x64 /p:WindowsTargetPlatformVersion=10.0.26100.0 /m:4 /v:minimal
    if ($LASTEXITCODE){throw 'MSBuild'}
    Copy-Item code/bin/server/windows/release/citizen-resources-core.dll "$dir/$id.dll" -Force
}
git apply --reverse ../native/dispatch.patch
if ($LASTEXITCODE){throw 'baseline'}
try { Build-ResourceCore A }
finally {
    git apply ../native/dispatch.patch
    if ($LASTEXITCODE){throw 'patch restore'}
}
Build-ResourceCore B
Get-FileHash "$dir/*.dll"
