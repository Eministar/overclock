$ErrorActionPreference='Stop'
Set-Location "$PSScriptRoot/../upstream"
if ((git rev-parse HEAD) -ne 'fc00247b5cc973ea00d5bea29e7cbfe9de9f6c68') {throw 'revision mismatch'}
git submodule update --init --depth 1 --jobs 4 vendor/curl vendor/toojpeg vendor/nghttp2 vendor/picohttpparser vendor/freetype vendor/imgui ext/native-doc-tooling
if ($LASTEXITCODE) {throw 'dependencies'}
$env:PYTHONPATH=(Resolve-Path code/tools/idl/deps).Path
& ./prebuild_natives.cmd
if ($LASTEXITCODE) {throw 'native headers'}
& ./code/tools/fxd/gen.ps1 -Game server
if ($LASTEXITCODE) {throw 'generation'}
function Build-ScriptingComponent([string]$name) {
    & "${env:ProgramFiles(x86)}\Microsoft Visual Studio\2022\BuildTools\MSBuild\Current\Bin\MSBuild.exe" code/build/server/windows/citizen-scripting-core.vcxproj /t:Build /p:Configuration=Release /p:Platform=x64 /p:WindowsTargetPlatformVersion=10.0.26100.0 /m:2 /v:minimal
    if ($LASTEXITCODE) {throw 'compile'}
    Copy-Item code/bin/server/windows/release/citizen-scripting-core.dll "../lab/native/$name.dll" -Force
}
git apply --reverse --check ../native/convar.patch 2>$null
if (!$LASTEXITCODE) {
    git apply --reverse ../native/convar.patch
    if ($LASTEXITCODE){throw 'baseline'}
}
git diff --quiet HEAD -- code/components/citizen-scripting-core/src/ConsoleScriptFunctions.cpp
if ($LASTEXITCODE){throw 'unexpected source changes'}
try {Build-ScriptingComponent ScriptBase}
finally {
    git apply ../native/convar.patch
    if ($LASTEXITCODE){throw 'patch'}
}
Build-ScriptingComponent ScriptFast
Get-FileHash ../lab/native/Script*.dll
