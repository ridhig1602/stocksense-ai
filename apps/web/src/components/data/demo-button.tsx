'use client';
import {useState} from 'react';
import {useRouter} from 'next/navigation';
import {Sparkles} from 'lucide-react';
import {api,Detail,selectDataset} from '@/lib/data-api';
import {Button} from '../ui/button';
export function DemoButton({disabled=false}:{disabled?:boolean}){const [busy,setBusy]=useState(false);const [error,setError]=useState('');const router=useRouter();return <div><Button disabled={busy||disabled} onClick={async()=>{setBusy(true);setError('');try{const value=await api<Detail>('/demo',{method:'POST'});selectDataset(value.dataset.id);window.dispatchEvent(new Event('stocksense-catalog'));router.push('/workspace/forecasts');}catch(e){setError((e as Error).message);}finally{setBusy(false);}}}><Sparkles size={15}/>{busy?'Preparing demo…':'Launch live demo'}</Button>{error&&<p className="small" role="alert">{error}</p>}</div>;}
