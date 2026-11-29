'use client';
import { useEffect, useRef, useState } from 'react';
import { useRouter } from 'next/navigation';
import { ArrowUpRight, Search, Command, X } from 'lucide-react';
import { modules, modulePath } from '@/lib/navigation';
import { Button } from './ui/button';

export function CommandMenu() {
  const [open,setOpen]=useState(false);
  const [query,setQuery]=useState('');
  const [selected,setSelected]=useState(0);
  const dialog=useRef<HTMLDialogElement>(null);
  const input=useRef<HTMLInputElement>(null);
  const trigger=useRef<HTMLButtonElement>(null);
  const router=useRouter();
  const results=modules.filter(item=>`${item.name} ${item.description}`.toLowerCase().includes(query.toLowerCase().trim()));
  useEffect(()=>{
    function shortcut(event:KeyboardEvent) {
      if((event.metaKey||event.ctrlKey)&&event.key.toLowerCase()==='k') {event.preventDefault();setOpen(value=>!value);}
    }
    window.addEventListener('keydown',shortcut);
    return ()=>window.removeEventListener('keydown',shortcut);
  },[]);
  useEffect(()=>{
    if(open){setQuery('');setSelected(0);dialog.current?.showModal();input.current?.focus();}
    else if(dialog.current?.open){dialog.current.close();trigger.current?.focus();}
  },[open]);
  useEffect(()=>{dialog.current?.querySelector(`[data-result="${selected}"]`)?.scrollIntoView({block:'nearest'});},[selected]);
  function choose(id:string){setOpen(false);router.push(modulePath(id));}
  return <>
    <Button variant="outline" ref={trigger} className="command-trigger" onClick={()=>setOpen(true)} aria-label="Search workspace" aria-haspopup="dialog"><Search size={15}/><span>Search workspace</span><kbd><Command size={10}/> K</kbd></Button>
    <dialog ref={dialog} className="command-dialog" aria-labelledby="command-title" onCancel={()=>setOpen(false)} onClose={()=>setOpen(false)} onClick={event=>{if(event.target===dialog.current)setOpen(false);}}>
      <div className="command-content"><h2 id="command-title" className="sr-only">Navigate your workspace</h2>
        <div className="command-input-row"><Search size={19}/><input ref={input} value={query} onChange={event=>{setQuery(event.target.value);setSelected(0);}} placeholder="Where would you like to go?" aria-label="Search modules" role="combobox" aria-autocomplete="list" aria-expanded="true" aria-controls="command-results" aria-activedescendant={results.length?`command-option-${selected}`:undefined} onKeyDown={event=>{
          if(event.key==='ArrowDown'){event.preventDefault();setSelected(i=>Math.min(i+1,results.length-1));}
          if(event.key==='ArrowUp'){event.preventDefault();setSelected(i=>Math.max(0,i-1));}
          if(event.key==='Enter'&&results[selected]){event.preventDefault();choose(results[selected].id);}
        }}/><Button variant="ghost" aria-label="Close search" onClick={()=>setOpen(false)}><X size={17}/></Button></div>
        <p className="command-label">WORKSPACE DESTINATIONS</p><ul id="command-results" role="listbox" aria-label="Modules" className="command-results">{results.map(({id,name,icon:Icon,phase},index)=><li key={id} id={`command-option-${index}`} role="option" aria-selected={index===selected} data-result={index} onMouseEnter={()=>setSelected(index)}><button tabIndex={-1} onClick={()=>choose(id)}><Icon size={18}/><span>{name}<small>Available</small></span><ArrowUpRight size={15}/></button></li>)}</ul>
        {!results.length&&<div className="command-empty"><Search size={24}/><p>No matching modules</p><small>Try “inventory”, “data”, or “reports”.</small></div>}
        <div className="command-foot"><span>↑ ↓ navigate</span><span>↵ open</span><span>esc close</span></div>
      </div>
    </dialog>
  </>;
}
