import {defineConfig} from 'vite'
import {readFileSync} from 'node:fs'

const results=JSON.parse(readFileSync('public/data/results.json'))
const stats=[[2,'Zahlenparser','Integer parser'],[0,'Lua-Scheduler','Lua scheduler'],[1,'Event-Dispatch','Event dispatch'],[10,'CPU-Zeit · ESX','CPU time · ESX']]
function highlights(){
 return stats.map(([id,de,en])=>{
 const row=results[id]
 const pct=lang=>row.change.toLocaleString(lang,{maximumFractionDigits:id===2?2:1,minimumFractionDigits:id===2?2:1}).replace('-','−')+'%'
 return '<a href="#benchmarks" data-row="'+id+'"><strong>['+pct('de')+'|'+pct('en')+']</strong><span>['+de+'|'+en+'] ↗</span><small>'+(id===2?'[4 Messpaare|4 pairs]':'[Einzelvergleich|Single pair]')+'</small></a>'
 }).join('')
}
export default defineConfig({base:'./',plugins:[{
 name:'one-page',transformIndexHtml:{order:'pre',handler(html){
 return html.replace('@stats',highlights()).replace(/\[([^\[\]|]+)\|([^\[\]|]+)\]/g,'<span lang="de">$1</span><span lang="en">$2</span>')
 }}
}]})
