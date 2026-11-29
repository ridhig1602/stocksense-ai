'use client';
import { useId, useState } from 'react';
import { formatNumber, Row } from '@/lib/data-api';

export function TrendChart({rows,metric,label}:{rows:Row[];metric:string;label:string}) {
 const [focus,setFocus]=useState<number|null>(null);const id=useId().replaceAll(':','');
 const points=rows.map((row,i)=>({row,i,value:typeof row[metric]==='number'?row[metric] as number:null}));
 const values=points.filter(p=>p.value!==null).map(p=>p.value as number);
 if(!values.length)return <div className="chart-unavailable">No usable {label.toLowerCase()} values in this selection.</div>;
 const min=Math.min(0,...values), max=Math.max(...values,1), range=max-min||1;
 const x=(index:number)=>25+(index/Math.max(1,rows.length-1))*650;
 const y=(value:number)=>190-(value-min)/range*165;
 let path='';let connected=false;
 for(const point of points){if(point.value===null){connected=false;continue;}path+=`${connected?'L':'M'}${x(point.i)} ${y(point.value)} `;connected=true;}
 const selected=points[Math.min(focus??points.length-1,points.length-1)];
 return <div className="live-chart"><div className="chart-readout" aria-live="polite"><span>{String(selected.row.date)}</span><strong>{formatNumber(selected.value,2)}</strong><small>{label}</small></div><svg viewBox="0 0 700 225" role="img" aria-label={`${label} over ${rows.length} observed periods`} onPointerMove={event=>{const box=event.currentTarget.getBoundingClientRect();setFocus(Math.max(0,Math.min(rows.length-1,Math.round(((event.clientX-box.left)/box.width*700-25)/650*(rows.length-1)))));}} onPointerLeave={()=>setFocus(null)}>
 <defs><linearGradient id={`live-${id}`} x1="0" y1="0" x2="0" y2="1"><stop stopColor="#6366F1" stopOpacity=".23"/><stop offset="1" stopColor="#6366F1" stopOpacity="0"/></linearGradient></defs>
 {[25,80,135,190].map(v=><line key={v} x1="25" x2="675" y1={v} y2={v} className="chart-gridline"/>)}
 {values.length===points.length&&<path d={`${path}L${x(points.length-1)} 190 L25 190Z`} fill={`url(#live-${id})`}/>}
 <path d={path} fill="none" stroke="var(--accent)" strokeWidth="2.8" strokeLinecap="round" strokeLinejoin="round"/>
 <line x1={x(selected.i)} x2={x(selected.i)} y1="15" y2="200" stroke="var(--muted)" strokeDasharray="3 5" opacity=".45"/>
 {selected.value!==null&&<circle cx={x(selected.i)} cy={y(selected.value)} r="5" fill="var(--cyan)" stroke="var(--panel)" strokeWidth="3"/>}
 </svg><div className="live-chart-axis"><span>{String(rows[0]?.date)}</span><span>{String(rows.at(-1)?.date)}</span></div><input className="chart-scrubber" aria-label={`Inspect ${label} period`} type="range" min="0" max={Math.max(0,rows.length-1)} value={focus??rows.length-1} onChange={e=>setFocus(Number(e.target.value))}/></div>;
}
export function Bars({rows,metric,label}:{rows:Row[];metric:string;label:string}) {
 const items=rows.filter(row=>typeof row[metric]==='number').slice(0,7);const max=Math.max(1,...items.map(row=>Math.abs(row[metric] as number)));
 if(!items.length)return <div className="chart-unavailable">No {label.toLowerCase()} data available.</div>;
 return <div className="live-bars">{items.map((row,i)=><div key={String(row.name)}><div><span title={String(row.name)}>{String(row.name)}</span><strong>{formatNumber(row[metric],1)}</strong></div><div className="bar-track"><span style={{width:`${Math.max(1,Math.abs(row[metric] as number)/max*100)}%`,background:i%2?'var(--cyan)':'var(--accent)'}}/></div></div>)}</div>;
}
export function SeasonHeatmap({values}:{values:{month:number;weekday:number;mean_quantity:number;observed_days:number}[]}) {
 const [selected,setSelected]=useState<string|null>(null);const max=Math.max(1,...values.map(v=>Math.abs(v.mean_quantity)));
 const months=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];const days=['Mon','Tue','Wed','Thu','Fri','Sat','Sun'];
 const chosen=values.find(v=>`${v.month}-${v.weekday}`===selected);
 return <div><div className="heatmap" role="group" aria-label="Mean observed daily quantity by month and weekday"><span/>{days.map(day=><span key={day}>{day}</span>)}{months.map((month,m)=><div className="heatmap-row" key={month}><span>{month}</span>{days.map((day,d)=>{const point=values.find(v=>v.month===m+1&&v.weekday===d);return <button key={day} className={point?'heat-cell':'heat-cell no-data'} style={point?{background:`color-mix(in srgb, var(--accent) ${15+Math.abs(point.mean_quantity)/max*75}%, var(--panel))`}:undefined} onFocus={()=>setSelected(`${m+1}-${d}`)} onMouseEnter={()=>setSelected(`${m+1}-${d}`)} onClick={()=>setSelected(`${m+1}-${d}`)} aria-label={`${month} ${day}: ${point?`${formatNumber(point.mean_quantity)} units across ${point.observed_days} observed days`:'no data'}`}/>;})}</div>)}</div><p className="chart-footnote" aria-live="polite">{chosen?`${months[chosen.month-1]} · ${days[chosen.weekday]}: ${formatNumber(chosen.mean_quantity)} average quantity over ${chosen.observed_days} observed days.`:'Select a cell to inspect its average and sample size. Missing days are not treated as zero.'}</p></div>;
}
