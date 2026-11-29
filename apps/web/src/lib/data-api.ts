export const API = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000';
export type Cell = string | number | boolean | null;
export type Row = Record<string, Cell>;
export type Dataset = {id:string;name:string;created_at:string;bytes:number;synthetic:boolean;status:string;records?:number;currency?:string;unit?:string;quality_score?:number};
export type Field = {id:string;label:string;aliases:string[]};
export type Options = {mapping:Record<string,string>;sheet:string|null;currency:string;unit:string;date_format:string;number_format:string;remove_duplicates:boolean;quarantine_invalid:boolean;derive_revenue:boolean};
export type Preview = {dataset:Dataset;columns:string[];rows:Row[];row_count:number;types:Record<string,string>;mapping:Record<string,string>;sheets:string[];sheet:string|null;blank_rows:number};
export type Capability = {id:string;label:string;enabled:boolean;requires:string[]};
export type Issue = {row:number;field:string;kind:string;message:string;severity:string};
export type Summary = {total_records:number;valid_records:number;invalid_records:number;processed_records:number;excluded_records:number;duplicate_records:number;missing_values:number;missing_by_field:Record<string,number>;outlier_records:number;quality_score:number;date_start:string|null;date_end:string|null;unique_products:number;available_fields:string[];actions:string[];score_method:string;completeness:number};
export type Detail = {dataset:Dataset;summary:Summary;options:Options;capabilities:Capability[];preview:Row[];issues?:Issue[];issue_count:number};
export type Paged<T> = {rows:T[];total:number;page:number;page_size:number};
export type Analysis = {
 dataset:Dataset;row_count:number;currency:string;unit:string;kpis:Record<string,number|null>;
 filters:{products:string[];categories:string[]};coverage:Record<string,number>;
 growth:{value:number|null;metric:string;comparison:string};series:Row[];products:Row[];categories:Row[];slow_movers:Row[];
 seasonality:{month:number;weekday:number;mean_quantity:number;observed_days:number}[];
 variability:{mean_daily_quantity:number;std_daily_quantity:number|null;coefficient_of_variation:number|null;observed_days:number}|null;
 promotions:Row[];correlations:Row[];profitability:Row[];customers:Row[];inventory:Row[];inventory_series:Row[];
 inventory_note:string;insights:string[];capabilities:Capability[];limits:string;
};
export function workspaceKey() {
 let key=localStorage.getItem('stocksense-workspace-key');
 if(!key){key=crypto.randomUUID().replaceAll('-','');localStorage.setItem('stocksense-workspace-key',key);}
 return key;
}
export function errorMessage(payload:unknown):string {
 if(typeof payload==='object'&&payload&&'detail' in payload){const detail=(payload as {detail:unknown}).detail;return typeof detail==='string'?detail:'Check the submitted fields and try again.';}
 return 'The request could not be completed.';
}
export async function api<T>(path:string, init:RequestInit={}):Promise<T> {
 let response:Response;
 try {response=await fetch(`${API}/api/v1/data${path}`,{...init,headers:{'X-Workspace-Key':workspaceKey(),...(init.body?{'Content-Type':'application/json'}:{}),...init.headers},signal:init.signal||AbortSignal.timeout(60000)});}
 catch(error){if(error instanceof DOMException&&error.name==='AbortError')throw error;throw new Error('The data service is unavailable. Start the backend, then retry.');}
 if(!response.ok)throw new Error(errorMessage(await response.json().catch(()=>({}))));
 if(response.status===204)return undefined as T;
 return response.json();
}
export async function download(id:string,kind:string) {
 const response=await fetch(`${API}/api/v1/data/datasets/${id}/export?kind=${kind}`,{headers:{'X-Workspace-Key':workspaceKey()}});
 if(!response.ok)throw new Error(errorMessage(await response.json()));
 const blob=await response.blob();const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;
 a.download=response.headers.get('content-disposition')?.match(/filename="([^"]+)"/)?.[1] || (response.headers.get('content-type')?.includes('json')?'preprocessing-summary.json':kind==='original'?'original-dataset':`${kind}-dataset.csv`);
 a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
export function selectDataset(id:string) {localStorage.setItem('stocksense-selected-dataset',id);window.dispatchEvent(new Event('stocksense-dataset'));}
export function uploadFile(file:File,onProgress:(n:number)=>void):Promise<Preview> {
 return new Promise((resolve,reject)=>{
  const xhr=new XMLHttpRequest();xhr.open('POST',`${API}/api/v1/data/upload`);xhr.setRequestHeader('X-Workspace-Key',workspaceKey());xhr.timeout=60000;
  xhr.upload.onprogress=event=>{if(event.lengthComputable)onProgress(Math.round(event.loaded/event.total*100));};
  xhr.onerror=()=>reject(new Error('Upload failed. Check that the backend is running.'));
  xhr.ontimeout=()=>reject(new Error('Upload timed out. Try a smaller file.'));
  xhr.onload=()=>{try{const data=JSON.parse(xhr.responseText);if(xhr.status>=200&&xhr.status<300)resolve(data);else reject(new Error(errorMessage(data)));}catch{reject(new Error('The server returned an unreadable response.'));}};
  const form=new FormData();form.append('file',file);xhr.send(form);
 });
}
export const defaultOptions:Options={mapping:{},sheet:null,currency:'INR',unit:'units',date_format:'auto',number_format:'decimal_dot',remove_duplicates:false,quarantine_invalid:true,derive_revenue:true};
export function formatNumber(value:Cell|undefined,decimals=1){return typeof value==='number'?new Intl.NumberFormat(undefined,{maximumFractionDigits:decimals}).format(value):value===null||value===undefined?'—':String(value);}
export function formatMoney(value:number|null|undefined,currency:string){if(value==null)return '—';try{return new Intl.NumberFormat(undefined,{style:'currency',currency,maximumFractionDigits:0}).format(value);}catch{return `${currency} ${formatNumber(value)}`;}}
