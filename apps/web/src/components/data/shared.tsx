'use client';
import { useEffect, useState } from 'react';
import { AlertCircle, ArrowDown, ArrowUp, ChevronLeft, ChevronRight, Database, RefreshCw } from 'lucide-react';
import { Button } from '../ui/button';
import { api, Dataset, formatNumber, Row, selectDataset } from '@/lib/data-api';

export function useDatasets() {
 const [datasets,setDatasets]=useState<Dataset[]>([]);const [selected,setSelected]=useState('');const [loading,setLoading]=useState(true);const [error,setError]=useState('');
 async function refresh(preferred?:string){setError('');setLoading(true);try{const rows=await api<Dataset[]>('/datasets');setDatasets(rows);const saved=preferred??localStorage.getItem('stocksense-selected-dataset');const id=rows.find(row=>row.id===saved)?.id||rows.find(row=>row.status==='processed')?.id||rows[0]?.id||'';setSelected(id);if(id)selectDataset(id);else localStorage.removeItem('stocksense-selected-dataset');}catch(e){setError((e as Error).message);}finally{setLoading(false);}}
 useEffect(()=>{void refresh();const reload=()=>{void refresh();};window.addEventListener('stocksense-catalog',reload);return()=>window.removeEventListener('stocksense-catalog',reload);},[]);
 function choose(id:string){setSelected(id);selectDataset(id);}
 return {datasets,selected,choose,refresh,loading,error};
}
export function ErrorNotice({message,onRetry}:{message:string;onRetry?:()=>void}) {return <div className="data-error" role="alert"><AlertCircle size={18}/><div><strong>Something needs attention</strong><p>{message}</p></div>{onRetry&&<Button variant="outline" onClick={onRetry}><RefreshCw size={14}/> Retry</Button>}</div>;}
export function DataSkeleton(){return <div className="data-skeleton" role="status" aria-label="Loading dataset"><div className="skeleton"/><div className="skeleton"/><div className="skeleton"/></div>;}
export function EmptyData(){return <div className="panel data-empty"><span className="empty-icon"><Database size={29}/></span><h2>Your data. Your perspective.</h2><p>Load a synthetic demo or upload a CSV/XLSX dataset to discover the analytical features your fields support.</p><Button asChild><a href="/workspace/data">Open data workspace</a></Button></div>;}
export function DatasetPicker({datasets,value,onChange}:{datasets:Dataset[];value:string;onChange:(id:string)=>void}){return <label className="dataset-picker"><span>Selected dataset</span><select aria-label="Selected dataset" value={value} onChange={e=>onChange(e.target.value)}>{!datasets.length&&<option value="">No datasets yet</option>}{datasets.map(d=><option key={d.id} value={d.id}>{d.name}{d.synthetic?' · Synthetic demo':''}{d.status!=='processed'?' · Not processed':''}</option>)}</select></label>;}
export function Table({rows,columns,caption,pageSize=8}:{rows:Row[];columns:{key:string;label:string}[];caption:string;pageSize?:number}) {
 const [query,setQuery]=useState('');const [page,setPage]=useState(1);const [sort,setSort]=useState<{key:string;desc:boolean}|null>(null);
 useEffect(()=>{setPage(1);},[rows,query,sort]);
 const filtered=rows.filter(row=>!query||Object.values(row).some(value=>String(value??'').toLowerCase().includes(query.toLowerCase())));
 if(sort)filtered.sort((a,b)=>{const left=a[sort.key],right=b[sort.key];if(left==null)return 1;if(right==null)return -1;const result=typeof left==='number'&&typeof right==='number'?left-right:String(left).localeCompare(String(right));return sort.desc?-result:result;});
 const pages=Math.max(1,Math.ceil(filtered.length/pageSize));
 return <div className="data-table-wrap"><div className="table-tools"><span>{filtered.length.toLocaleString()} results</span><input aria-label={`Search ${caption}`} placeholder="Search this table…" value={query} onChange={e=>setQuery(e.target.value)}/></div><div className="table-scroll" tabIndex={0} role="region" aria-label={caption}><table className="data-table"><caption className="sr-only">{caption}</caption><thead><tr>{columns.map(col=><th key={col.key} aria-sort={sort?.key===col.key?(sort.desc?'descending':'ascending'):'none'}><button onClick={()=>setSort({key:col.key,desc:sort?.key===col.key?!sort.desc:false})}>{col.label}{sort?.key===col.key?(sort.desc?<ArrowDown size={11}/>:<ArrowUp size={11}/>):null}</button></th>)}</tr></thead><tbody>{filtered.slice((page-1)*pageSize,page*pageSize).map((row,i)=><tr key={i}>{columns.map(col=><td key={col.key} title={String(row[col.key]??'')}>{formatNumber(row[col.key],2)}</td>)}</tr>)}{!filtered.length&&<tr><td colSpan={columns.length} className="table-empty">No matching records.</td></tr>}</tbody></table></div><div className="table-pagination"><span>Page {Math.min(page,pages)} of {pages}</span><Button variant="ghost" aria-label={`Previous page of ${caption}`} disabled={page<=1} onClick={()=>setPage(p=>p-1)}><ChevronLeft size={15}/></Button><Button variant="ghost" aria-label={`Next page of ${caption}`} disabled={page>=pages} onClick={()=>setPage(p=>p+1)}><ChevronRight size={15}/></Button></div></div>;
}
