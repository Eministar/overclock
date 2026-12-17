$ErrorActionPreference='Stop'
Set-Location "$PSScriptRoot/.."
function Get-LabRepository([string]$name,[string]$url,[string]$revision) {
    $dir="lab/$name"
    if (!(Test-Path $dir)) {
        git init $dir
        git -C $dir fetch --depth 1 $url $revision
        if ($LASTEXITCODE){throw 'fetch'}
        git -C $dir checkout --detach FETCH_HEAD
    }
    if ((git -C $dir rev-parse HEAD) -ne $revision){throw 'Unexpected revision'}
}
function Get-LabAsset([string]$file,[string]$url,[string]$hash) {
    if (!(Test-Path $file)){Invoke-WebRequest -Uri $url -OutFile $file}
    if ((Get-FileHash $file).Hash -ne $hash){throw 'Download checksum mismatch'}
}
Get-LabRepository cfx-data https://github.com/citizenfx/cfx-server-data.git bb4991a608977650e59c647961dcf39d7ea98599
Get-LabRepository esx https://github.com/esx-framework/esx_core.git 03c3fc7cf41c91663d24b55b7989bc12e39ebc98
Get-LabAsset lab/oxmysql.zip https://github.com/overextended/oxmysql/releases/download/v2.15.0/oxmysql.zip 6208551bbc5fd9e907ea35324ada7da77a8f70a316942e5bf77019cf95f1a4c4
Get-LabAsset lab/ox_lib.zip https://github.com/overextended/ox/releases/download/v3.43.2/ox_lib.zip 3c5cd9642fd94c2783591781251ca5c9e579b9cc952b7572b00fcce1345a1008
Get-LabAsset lab/PresentMon.exe https://github.com/GameTechDev/PresentMon/releases/download/v2.6.1/PresentMon-2.6.1-x64.exe 809c339627136cb618b1c702a330045614d90bed42a9a4c74f0d817d8142845a
if (!(Test-Path lab/oxdeps/ox_lib)){Expand-Archive lab/ox_lib.zip lab/oxdeps -Force}
if (!(Test-Path lab/oxdeps/oxmysql)){Expand-Archive lab/oxmysql.zip lab/oxdeps -Force}
