import React from 'react';
import './tasks-card.css';
import {CardDragHandle} from './card-grid';
import Chevron from './chevron';

// A permissão para marcar cada item é definida pela API para o usuário atual.
export default function TasksCard({lists=[],onToggleItem,onCompleteList,onEdit,editableIds=[],busy=false,alertIds=new Set(),onMinimize}){
 return <section className="tasks-card" aria-label="Tarefas do dia">
  <div className="tasks-heading"><div><span className="eyebrow">ORGANIZE SEU DIA</span><h2>Tarefas e alertas</h2><p>Acompanhe as tarefas de hoje e os próximos avisos.</p></div><div className="task-heading-controls"><CardDragHandle/><span className="tasks-heading-icon" aria-hidden="true">{alertIds.size?'◷':'✓'}</span>{onMinimize&&<button type="button" className="task-minimize" title="Minimizar tarefas" aria-label="Minimizar tarefas" onClick={onMinimize}><Chevron direction="up"/></button>}</div></div>
  {!lists.length?<p className="tasks-empty">Nenhuma tarefa para hoje.</p>:<div className="tasks-lists">{lists.map(list=>{
   const items=list.items||[],done=list.summary?.completedItems??items.filter(item=>item.done).length,total=list.summary?.totalItems??list.totalItems??items.length,allDone=list.summary?.allDone??false;
   return <article className={'task-list'+(list.completed?' is-complete':'')+(alertIds.has(`${list.id}|${list.date}`)?' is-alert':'')} tabIndex={-1} key={`${list.id}|${list.date}`}>
    <div className="task-list-heading"><div><h3>{alertIds.has(`${list.id}|${list.date}`)&&<span className="task-list-alert-icon" aria-label="Alerta de tarefa">◷ </span>}{list.title}</h3><div className="task-list-meta">{list.date&&<small>{list.date.split("-").reverse().join("/")}{list.time?" · "+list.time:""}</small>}{onEdit&&editableIds.includes(list.id)&&<button type="button" className="task-edit" onClick={()=>onEdit(list.id)} aria-label={"Editar tarefa: "+list.title}>✎ Editar</button>}</div>{list.description&&<p>{list.description}</p>}</div><span className="task-list-progress" title={list.statusMode==='individual'?'Suas tarefas':'Progresso compartilhado'}>{done}/{total}</span></div>
    <div className="task-items">{items.map(item=><label className={'task-item'+(item.done?' is-done':'')} key={item.id}>
     <input type="checkbox" checked={!!item.done} disabled={busy||!item.canComplete} onChange={e=>onToggleItem(list,item,e.target.checked)}/>
     <span><strong>{item.title}</strong>{(item.role||item.assigneeLabel||item.assignedElsewhere)&&<small>{[item.role,item.assignedElsewhere?"Atribuída a outra pessoa":item.assigneeLabel].filter(Boolean).join(" · ")}</small>}</span>
    </label>)}</div>
    <div className="task-list-footer">{list.completed?<span className="task-complete-label">✓ {list.statusMode==='individual'?'Sua lista concluída':'Lista concluída'}</span>:<span>{allDone?'Tudo pronto para concluir':`${done} de ${total} ${list.statusMode==='individual'?'suas tarefas concluídas':'tarefas concluídas'}`}</span>}{!list.completed&&list.canComplete&&<button type="button" className="task-finish" disabled={busy||!allDone} onClick={()=>onCompleteList(list)}>Concluir lista</button>}</div>
   </article>
  })}</div>}
 </section>
}
