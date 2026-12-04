import {useEffect,useRef,useState} from 'react';
import {readDraft,writeDraft,deleteDraft} from './draft-cache.js';
export function useDraft(userId,type,initial,enabled=true){
 const key=`${String(userId)}:${type}`, [value,setValue]=useState(initial),[ready,setReady]=useState(!enabled),[warning,setWarning]=useState(''),[recovered,setRecovered]=useState(false),queue=useRef(Promise.resolve()),cleared=useRef(false);
 useEffect(()=>{if(!enabled)return;let active=true;readDraft(key).then(saved=>{if(active&&saved&&typeof saved==='object'){setValue(saved);setRecovered(true)}}).catch(()=>{if(active)setWarning('Não foi possível acessar o rascunho automático neste navegador.')}).finally(()=>{if(active)setReady(true)});return()=>{active=false}},[key,enabled]);
 useEffect(()=>{if(!enabled||!ready||cleared.current)return;queue.current=queue.current.catch(()=>{}).then(()=>writeDraft(key,value)).catch(()=>setWarning('Não foi possível salvar o rascunho automático neste navegador.'))},[key,value,ready,enabled]);
 async function clear(){if(!enabled)return;cleared.current=true;await queue.current.catch(()=>{});try{await deleteDraft(key)}catch{}}
 return {value,setValue,ready,warning,recovered,clear};
}
