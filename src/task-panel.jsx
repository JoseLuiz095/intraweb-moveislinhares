import React,{useEffect,useRef,useState} from 'react';
import {alertedTasks,pendingTasksThroughToday} from './task-alert.js';
import {localDateKey} from './calendar.js';
import TasksCard from './tasks-card';
import Chevron from './chevron';
import './task-panel.css';
import {useDismissOutside} from './use-dismiss-outside';

// Sempre visível no mural, ao lado da agenda; as ações continuam sujeitas às permissões da API.
export default function TaskPanel({lists,onToggleItem,onCompleteList,onCreate,onEdit,editableIds=[],managementLists=[],collapsible=false,open=true,onOpenChange,id="task-panel",alertInterval=5,alertDuration=5,onAlertSettings,onTestAlert}){
 const [now,setNow]=useState(()=>new Date());
 const alertOptions=useRef(null), taskOptions=useRef(null);
 useDismissOutside(alertOptions,!!onAlertSettings,()=>{if (alertOptions.current?.open) alertOptions.current.open=false});
 useDismissOutside(taskOptions,managementLists.length>0,()=>{if (taskOptions.current?.open) taskOptions.current.open=false});
 useEffect(()=>{const timer=setInterval(()=>setNow(new Date()),1000);return()=>clearInterval(timer)},[]);
 const alertIds=new Set([...alertedTasks(lists,now),...pendingTasksThroughToday(lists,now)].map(list=>`${list.id}|${list.date}`));
 const visibleLists=lists.filter(list=>list.date===localDateKey(now)||alertIds.has(`${list.id}|${list.date}`)).sort((a,b)=>a.date.localeCompare(b.date)||String(a.time||'99:99').localeCompare(String(b.time||'99:99'))||String(b.createdAt||'').localeCompare(String(a.createdAt||''))); 
 const pending=visibleLists.filter(list=>!list.completed&&((list.items||[]).some(item=>item.canComplete&&!item.done)||(list.canComplete&&list.summary?.allDone))).length;
 return <aside id={id} tabIndex={-1} className={'tasks-side-panel'+(collapsible?' tasks-home-panel':'')+(collapsible&&!open?' tasks-collapsed':'')+(pending?' has-task-alert':'')} aria-label="Tarefas de hoje">
  {collapsible&&!open&&<button type="button" className="task-floating-toggle" aria-expanded="false" aria-controls={id+'-content'} onClick={()=>onOpenChange?.(true)} title="Expandir tarefas" aria-label={`Expandir tarefas${pending?`: ${pending} pendente(s)`:''}`}><Chevron direction="down"/>{pending>0&&<b aria-hidden="true">{pending}</b>}</button>}
  <div id={collapsible?id+'-content':undefined} hidden={collapsible&&!open}><TasksCard onMinimize={collapsible?()=>onOpenChange?.(false):undefined} alertIds={alertIds} lists={visibleLists} onToggleItem={onToggleItem} onCompleteList={onCompleteList} editableIds={editableIds} onEdit={onEdit}/>
  <div className="tasks-side-actions"><button type="button" onClick={onCreate}>＋ Criar Tarefa</button>{onAlertSettings&&<details className="task-alert-settings" ref={alertOptions}><summary>Configurar alerta</summary><label>Duração do alerta<select value={alertDuration} onChange={e=>onAlertSettings({durationSeconds:Number(e.target.value)})}>{[1,3,5,10,15,30].map(n=><option key={n} value={n}>{n} {n===1?'segundo':'segundos'}</option>)}</select></label><label>Pausa entre alertas<select value={alertInterval} onChange={e=>onAlertSettings({intervalMinutes:Number(e.target.value)})}>{[1,5,10,15,30,60].map(n=><option key={n} value={n}>{n} {n===1?'minuto':'minutos'}</option>)}</select></label><small>O ciclo se repete enquanto houver tarefas pendentes.</small>{onTestAlert&&<button type="button" className="task-test-alert" disabled={!pending} onClick={onTestAlert}>Testar alerta agora</button>}</details>}{managementLists.length>0&&<details className="task-management-picker" ref={taskOptions}><summary>Gerenciar tarefas ({managementLists.length})</summary><div>{managementLists.map(item=><button key={item.id} type="button" onClick={()=>onEdit?.(item.id)}>{item.title}<small>{item.active===false?'Encerrada':'Ativa'}</small></button>)}</div></details>}</div></div>
 </aside>;
}
