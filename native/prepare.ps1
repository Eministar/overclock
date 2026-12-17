$ErrorActionPreference='Stop'
Set-Location "$PSScriptRoot/.."
if (!(Test-Path upstream)) {
    git init upstream
    git -C upstream remote add origin https://github.com/citizenfx/fivem.git
    git -C upstream fetch --depth 1 origin fc00247b5cc973ea00d5bea29e7cbfe9de9f6c68
    git -C upstream checkout --detach FETCH_HEAD
}
Set-Location upstream
if ((git rev-parse HEAD) -ne 'fc00247b5cc973ea00d5bea29e7cbfe9de9f6c68'){throw 'revision differs'}
$modules=git config -f .gitmodules --get-regexp 'path$' | ForEach-Object {($_ -split ' ')[-1]} | Where-Object {$_ -match '^vendor/(boost-|fmtlib|rapidjson|jitasm|tbb|cpp-url|eastl|eabase|zlib|minizip|cpr|concurrentqueue|pplx|uvw|libuv|botan|openssl|lua$|msgpack-c|lua-cmsgpack|nljson|minhook|udis86|utfcpp|range-v3)'}
git submodule update --init --jobs 6 --depth 1 -- $modules
if ($LASTEXITCODE){throw 'submodules'}
python -m pip install --target code/tools/idl/deps ply==3.11 six==1.17.0 jinja2==3.1.6 MarkupSafe==3.0.4
if ($LASTEXITCODE){throw 'idl dependencies'}
$env:PYTHONPATH=(Resolve-Path code/tools/idl/deps).Path
Set-Location code/client/citicore
foreach ($name in 'fxIBase','fxcore') {
    python ../../tools/idl/header.py -o "$name.h" -I . "$name.idl"
    if ($LASTEXITCODE){throw 'IDL'}
}
