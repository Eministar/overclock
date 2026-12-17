type Result={group:string;title:string;labels:string[];reference:number;candidate:number;unit:string;change:number|null;ci:number[]|null;higher:boolean;status:string;limit:string;method:string;sample:string;hardware:string;os:string;source:string;version:string;fxserver:string;date:string;pairs:number[][]}
const el=<T extends HTMLElement=HTMLElement>(id:string)=>document.getElementById(id) as T
const locale=el<HTMLSelectElement>('lang')
const group=el<HTMLSelectElement>('group'),metric=el<HTMLSelectElement>('metric')
const de=()=>document.documentElement.lang==='de'
const tr=(a:string,b:string)=>de()?a:b
const fmt=(n:number)=>n.toLocaleString(tr('de','en'),{maximumFractionDigits:2})
const dict:Record<string,string>={
 'Native calls':'Native Aufrufe','Client · still':'Client · Stand','Client · city':'Client · Fahrt','Lua scheduler':'Lua-Scheduler','Native dispatch':'Nativer Dispatch',Missing:'Fehlender Wert',Signed:'Mit Vorzeichen',Float:'Gleitkommazahl',String:'Zeichenkette',Bool:'Wahrheitswert','CPU time':'CPU-Zeit','CPU cycles':'CPU-Zyklen','Busiest thread':'Am stärksten ausgelasteter Thread','Peak working set':'Maximaler Arbeitssatz','Hitch warnings':'Hitch-Warnungen','Regular work':'Reguläre Arbeit','Peak workload P99':'Spitzenlast P99','Database P99':'Datenbank P99','Wait(0) interval P95':'Wait(0)-Intervall P95','Average FPS':'Mittlere FPS','1% low':'1 % Low','0.1% low':'0,1 % Low',
 Preliminary:'Vorläufig',Repeated:'Wiederholt',Observed:'Beobachtet',Inconclusive:'Unklar',billion:'Mrd.',count:'Anzahl',
 'Median per 10,000 local events':'Median für 10.000 lokale Events','Mean of block medians per 130,000 calls':'Mittel der Blockmediane für 130.000 Aufrufe','ESX + MariaDB · 128 simulated records':'ESX + MariaDB · 128 simulierte Datensätze',
 'First block excluded due to concurrent builds.':'Erster Block wegen paralleler Builds ausgeschlossen.',
 'Relative change and 95% t interval use paired percentages. Exploratory, eight endpoints.':'Änderung und 95-%-Intervall basieren auf gepaarten Prozentwerten. Explorativ, acht Messgrößen.',
 'Local events only. Background load varied. No real multiplayer traffic.':'Lokale Events bei wechselnder Hintergrundlast. Kein realer Mehrspielerbetrieb.',
 'Build switch, client crash before E and restart. No causal FPS claim.':'Buildwechsel, Clientabsturz vor E und Neustart. Ursache der FPS-Differenz offen.'}
function text(s:string){return de()?dict[s]??s.replace('Integer','Ganzzahl').replace('Reference','Referenz').replace('Variant','Variante').replace('Package','Paket').replace('Stock','Standard').replace('Restart','Neustart').replace('scripts','Skripte').replace('script','Skript').replace('4 pairs · 18 rounds each','4 Paare · je 18 Runden').replace('per run','je Lauf').replace('1 pair','1 Paar').replace('rounds','Runden').replace('frames','Frames'):s}
const rows:Result[]=[]
let current=10
function render(){
 if(!rows.length)return
 const r=rows[current]
 renderTable(r)
 group.replaceChildren(...Array.from(new Set(rows.map(v=>v.group)),g=>new Option(text(g),g)))
 group.value=r.group
 metric.replaceChildren(...rows.flatMap((v,i)=>v.group===r.group?[new Option(text(v.title),String(i))]:[]))
 metric.value=String(current)
 const vals=[r.reference,r.candidate]
 const bars=vals.map((n,i)=>'<div class="bar"><span>'+text(r.labels[i])+'</span><b>'+fmt(n)+' '+text(r.unit)+'</b><div><i style="width:'+n/Math.max(...vals,.001)*100+'%"></i></div></div>').join('')
 const delta=r.change===null?tr('Beide null','Both zero'):(r.change>0?'+':'')+fmt(r.change)+'%'
 const bad=r.change!==null&&r.change!==0&&(r.change>0)!==r.higher
 el('chart').innerHTML='<div class="heading"><b>'+text(r.status)+' · '+(r.higher?tr('Mehr ist besser','Higher is better'):tr('Weniger ist besser','Lower is better'))+'</b><strong class="'+(bad?'bad':'')+'">'+delta+'</strong></div>'+bars+
 '<p>'+text(r.method)+' · '+text(r.sample)+'</p>'+(r.ci?'<p>'+tr('95-%-Intervall ','95% CI ')+r.ci.map(fmt).join(tr('% bis ','% to '))+'% · '+r.pairs.map(p=>p.map(fmt).join(' → ')).join(' / ')+' ms</p>':'')+
 '<p>'+text(r.limit)+'</p><small>'+r.hardware+' · '+r.os+' · FXServer '+r.fxserver+' · '+r.date+'</small> <a href="./data/'+r.source+'">'+tr('Quelle','Source')+' CSV ↓</a>'
}
function language(){
 const auto=(navigator.languages?.length?navigator.languages:[navigator.language]).find(x=>/^(de|en)\b/i.test(x))
 document.documentElement.lang=locale.value==='auto'?(auto?.toLowerCase().startsWith('de')?'de':'en'):locale.value
 locale.options[0].text='Auto · '+document.documentElement.lang.toUpperCase()
 document.title='OVERCLOCK™ — '+tr('FiveM-Serveroptimierung','FiveM Server Performance')+' · STAR Labs'
 document.querySelector('meta[name=description]')!.setAttribute('content',tr('Serverseitige FiveM-Optimierung von STAR Labs mit lokalen Messwerten, Technik und Grenzen.','Server-side FiveM optimization by STAR Labs with local benchmarks, technology and limitations.'))
 const vendor=tr('Herstellerangabe','Vendor-reported'),planned=tr('Geplant','Planned'),unknown=tr('Unbekannt','Unknown')
 const exp=tr('Experimentell','Experimental')
 const features=[
 ['Native FXServer',vendor,exp],['Lua',vendor,exp],['Event dispatch',vendor,exp],[tr('Native Aufrufe','Native calls'),vendor,exp],['Multithreading',vendor,planned],['JSON / MsgPack',vendor,planned],[tr('Neustarts','Restarts'),vendor,tr('Nur gemessen','Measured only')],['OneSync',unknown,planned],['Streaming',vendor,planned],
 [tr('Clientzusatz','Client add-on'),unknown,tr('Keiner','None'),tr('Keiner','None')],[tr('Messdaten','Evidence'),vendor,tr('Lokale CSVs','Local CSVs'),'Docs'],['Rollback',tr('Dateien','Files'),tr('Scheduler-Sicherung','Scheduler backup'),tr('Dateien','Files')],[tr('Plattform','Platform'),'Windows x64','Windows x64','Windows / Linux'],[tr('Preis','Price'),tr('Ab 20 USD','From $20'),tr('Kein Angebot','No offer'),'Cfx.re'],[tr('Status','Availability'),tr('Lizenz','License'),tr('Vorschau','Preview'),tr('Verfügbar','Available')]]
 el('features').innerHTML=features.map(([k,a,b,c])=>'<tr><th>'+k+'</th><td>'+(c||tr('Standard','Stock'))+'</td><td>'+a+'</td><td>'+b+'</td></tr>').join('')
 render()
}
try{const saved=localStorage.getItem('oc-language');if(saved==='en'||saved==='de')locale.value=saved}catch{/* storage disabled */}
locale.onchange=()=>{try{localStorage.setItem('oc-language',locale.value)}catch{/* session only */}language()}
window.addEventListener('languagechange',language)
language()
group.onchange=()=>{current=rows.findIndex(r=>r.group===group.value);render()}
metric.onchange=()=>{current=Number(metric.value);render()}
document.querySelectorAll<HTMLElement>('[data-row]').forEach(a=>a.onclick=()=>{current=Number(a.dataset.row);render()})
fetch('./data/results.json').then(r=>r.json()).then(data=>{rows.push(...data);render()}).catch(()=>{el('chart').textContent=tr('Daten nicht verfügbar','Data unavailable')})
const menu=el('menu')
function toggle(open:boolean){menu.setAttribute('aria-expanded',String(open));el('nav').classList.toggle('open',open)}
menu.onclick=()=>toggle(!el('nav').classList.contains('open'))
el('nav').onclick=()=>toggle(false)
document.addEventListener('keydown',e=>{if(e.key==='Escape')toggle(false)})
const sections=Array.from(document.querySelectorAll('section'))
function active(){
 const section=sections.filter(s=>s.getBoundingClientRect().top<=100).pop()??sections[0]
 const id=window.scrollY+innerHeight>=document.documentElement.scrollHeight-2?'docs':section.id
 document.querySelectorAll<HTMLAnchorElement>('nav a').forEach(a=>a.classList.toggle('active',a.hash==='#'+id))
}
active()
window.addEventListener('scroll',active,{passive:true})
const observer=new IntersectionObserver(entries=>entries.forEach(e=>{if(e.isIntersecting){e.target.classList.add('seen');observer.unobserve(e.target)}}))
sections.slice(1).forEach(s=>observer.observe(s))
const wave=el('wave')
for(let i=0;i<42;i++){
 const path=document.createElementNS('http://www.w3.org/2000/svg','path')
 const u=i/41
 let d=''
 for(let x=0;x<=510;x+=3){
 const y=178+72*u-145*Math.exp(-(((x-345+125*u)/78)**2))+35*Math.sin(x/54+u*4)-45*Math.exp(-(((x-130)/75)**2))
 d+=(x?'L':'M')+x+' '+y.toFixed(1)
 }
 path.setAttribute('d',d)
 path.style.animationDelay=(-u*3)+'s'
 wave.append(path)
}

new IntersectionObserver(([entry])=>wave.classList.toggle('paused',!entry.isIntersecting)).observe(wave)

function renderTable(first:Result){
 const series=el<HTMLSelectElement>('series')
 const groups=['ESX · 3600','Native calls','Events','ESX · 1200','Client · still','Client · city']
 series.replaceChildren(...groups.map(g=>new Option(text(g),g)))
 series.value=first.group
 series.onchange=()=>{current=rows.findIndex(r=>r.group===series.value);render()}
 const events=first.group==='Events'
 el('ref').textContent=text(first.labels[0])
 el('opt').textContent=events?'OC C / D':first.labels[1]==='Package E'?'OC E':text(first.labels[1])
 const date=new Intl.DateTimeFormat(tr('de-DE','en-GB'),{dateStyle:'medium',timeZone:'UTC'}).format(new Date(first.date))
 el('context').textContent=date+(first.labels[1]==='Package E'?' · OC E = OVERCLOCK':'')+' · FXServer '+first.fxserver+' · '+text(first.method)+(first.ci?tr(' · Δ aus vier Paaren',' · Δ from four pairs'):'')
 const raw=el<HTMLAnchorElement>('raw')
 raw.href='./data/'+first.source
 raw.hidden=first.group.startsWith('ESX')
 const table=el('measurements')
 table.replaceChildren()
 rows.forEach((r,i)=>{
  if(r.group!==first.group)return
  const row=document.createElement('tr')
  const heading=document.createElement('th')
  heading.scope='row'
  const link=document.createElement('a')
  link.href='#benchmarks'
  link.textContent=text(r.title)+(events?' · '+r.labels[1].slice(-1):'')
  link.onclick=()=>{current=i;render();metric.focus({preventScroll:true})}
  heading.append(link)
  row.append(heading)
  if(i===current)row.className='selected'
  row.onclick=e=>{if(e.target!==link)link.click()}
  for(const n of [r.reference,r.candidate]){
   const cell=document.createElement('td')
   cell.textContent=fmt(n)+(r.unit==='count'?'':' '+text(r.unit))
   row.append(cell)
  }
  const delta=document.createElement('td')
  const d=r.change
  const flat=d===0||d===null
  delta.className=flat||r.status==='Inconclusive'?'neutral':(d>0)===r.higher?'good':'bad'
  delta.textContent=flat?tr('Gleich','Equal'):(d>0?'+':'−')+fmt(Math.abs(d))+' %'
  if(r.status==='Inconclusive')delta.textContent+=' *'
  row.append(delta)
  table.append(row)
 })
 if(first.ci)el('context').textContent+=tr(' · * statistisch unklar',' · * inconclusive')
}
