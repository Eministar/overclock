"""Read-only, heuristic inventory. Never emit source lines or SQL literals."""
import hashlib, json, os, re, sys
from pathlib import Path
RULES = {
    r'\b(?:Wait|Delay)\(\s*0\s*\)|\bsetTick\(': 'Tick-Frequenz im Profiler prüfen',
    r'\b(?:GetPlayers|GetAllVehicles|GetAllPeds|GetGamePool)\(': 'Wiederholte Scans im selben Tick messen',
    r'\b(?:TriggerClientEvent|emitNet)\([^,]+,\s*-1\b': 'Empfänger und Nutzlast des Broadcasts prüfen',
    r'\b(?:Thread\.Sleep|readFileSync|MySQL\.Sync|\.Result\b)': 'Blockierung messen und asynchronen Ersatz prüfen',
    r'\b(?:MySQL\.|oxmysql|SELECT\s+\*)': 'Abfragezahl pro Request und EXPLAIN prüfen',
    r'\b(?:while\s+true|while\s*\(true\)|setInterval\()': 'Abbruch, Timerintervall und Yield prüfen',
}
def scan(root):
    findings,assets,dependencies,skipped=[],{},[],[]
    for folder,dirs,files in os.walk(root):
        dirs[:]=[d for d in dirs if d not in ('.git','node_modules','cache') and not (Path(folder)/d).is_junction()]
        if '.fxap' in files:
            dirs.clear()
            skipped.append(str(Path(folder).relative_to(root)))
            continue
        for name in sorted(files):
            p=Path(folder)/name
            if p.is_symlink(): continue
            path=str(p.relative_to(root))
            ext=p.suffix.lower()
            if ext in '.ytd .ydr .yft .ydd .ymap .ytyp .ybn .ymt'.split():
                with p.open('rb') as f:
                    key=hashlib.file_digest(f,'sha256').hexdigest()
                assets.setdefault(key,dict(bytes=p.stat().st_size,paths=[]))['paths'].append(path)
            if ext not in ('.lua','.cs','.js') or p.stat().st_size>4_000_000: continue
            raw=p.read_bytes()
            if raw.startswith(b'FXAP') or b'\0' in raw: continue
            for i,line in enumerate(raw.decode(errors='replace').splitlines(),1):
                if line.lstrip().startswith(('--','//')): continue
                if name in ('fxmanifest.lua','__resource.lua'):
                    dependencies.extend((path,x) for x in re.findall(r"""\bdependency\s*['"]([^'"]+)""",line))
                for regex,hint in RULES.items():
                    if re.search(regex,line,re.I): findings.append((path,i,hint))
    return dict(review=findings,assets=assets,dependencies=dependencies,skipped=skipped)
if __name__=='__main__':
    print(json.dumps(scan(Path(sys.argv[1]).resolve(strict=True)),indent=2))
