import React,{createContext,useContext,useEffect,useRef,useState} from 'react';
import './card-grid.css';

const DragContext=createContext(null);
export function CardDragHandle(){
 const control=useContext(DragContext);if(!control)return null;
 const {slot,id,index,current,busy,swap,setDragging,setHovered}=control;
 return <button type="button" draggable={!busy} className="card-drag-handle" title={'Arraste ou use as setas do teclado para mover '+slot.label} aria-label={'Arrastar '+slot.label} onDragStart={e=>{e.dataTransfer.effectAllowed='move';e.dataTransfer.setData('text/plain',id);setDragging(id)}} onDragEnd={()=>{setDragging('');setHovered('')}} onKeyDown={e=>{if(e.key==='ArrowLeft'||e.key==='ArrowUp'){e.preventDefault();swap(id,current[index-1])}if(e.key==='ArrowRight'||e.key==='ArrowDown'){e.preventDefault();swap(id,current[index+1])}}}>⠿</button>;
}
export function normalizeOrder(order,ids){return Array.isArray(order)&&order.length===ids.length&&new Set(order).size===ids.length&&order.every(x=>ids.includes(x))?order:[...ids]}
export function swapCards(order,source,target){const a=order.indexOf(source),b=order.indexOf(target);if(a<0||b<0||a===b)return order;const next=[...order];[next[a],next[b]]=[next[b],next[a]];return next}
export default function CardGrid({page,slots,order,onSave}){
 const ids=slots.map(x=>x.id),signature=JSON.stringify(ids),incoming=JSON.stringify(normalizeOrder(order,ids));
 const [current,setCurrent]=useState(()=>normalizeOrder(order,ids)),[dragging,setDragging]=useState(''),[hovered,setHovered]=useState(''),[busy,setBusy]=useState(false),[message,setMessage]=useState('');const locked=useRef(false);
 useEffect(()=>setCurrent(JSON.parse(incoming)),[incoming,signature]);
 async function swap(source,target){if(locked.current)return;const next=swapCards(current,source,target);if(next===current)return;const previous=current;setCurrent(next);locked.current=true;setBusy(true);try{await onSave(page,next);setMessage('Posição dos cards salva.')}catch(e){setCurrent(previous);setMessage('Não foi possível salvar a posição dos cards.')}finally{locked.current=false;setBusy(false)}}
 return <><div className={'card-grid card-grid-'+page+(slots.some(x=>x.collapsed)?' has-collapsed':'')} aria-label={page==='home'?'Cards do início':'Cards do mural'}>{current.map((id,index)=>{const slot=slots.find(x=>x.id===id);if(!slot)return null;const control=slot.collapsed?null:{slot,id,index,current,busy,swap,setDragging,setHovered};return <div key={id} className={'card-slot card-slot-'+id+(slot.collapsed?' slot-collapsed':'')+(dragging===id?' is-dragging':'')+(hovered===id?' drag-target':'')} onDragOver={e=>{if(dragging&&dragging!==id&&!slot.collapsed){e.preventDefault();if(hovered!==id)setHovered(id)}}} onDragLeave={e=>{if(!e.currentTarget.contains(e.relatedTarget))setHovered('')}} onDrop={e=>{e.preventDefault();const from=e.dataTransfer.getData('text/plain');if(from)swap(from,id);setDragging('');setHovered('')}}><DragContext.Provider value={control}>{slot.content}</DragContext.Provider></div>})}</div><span className="sr-only" aria-live="polite">{message}</span></>;
}
