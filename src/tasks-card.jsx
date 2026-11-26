import React from 'react';
import './tasks-card.css';

// A permissão para marcar cada item é definida pela API para o usuário atual.
export default function TasksCard({lists=[],onToggleItem,onCompleteList,onEdit,editableIds=[],busy=false}){
 return <section className="tasks-card" aria-label="Tarefas do dia">
  <div className="tasks-heading"><div><span className="eyebrow">ORGANIZE SEU DIA</span><h2>Tarefas de hoje</h2><p>Acompanhe seus compromissos e listas.</p></div><span className="tasks-heading-icon" aria-hidden="true">✓</span></div>
  {!lists.length?<p className="tasks-empty">Nenhuma tarefa para hoje.</p>:<div className="tasks-lists">{lists.map(list=>{
   const items=list.items||[],done=list.summary?.completedItems??items.filter(item=>item.done).length,total=list.summary?.totalItems??list.totalItems??items.length,allDone=list.summary?.allDone??false;
   return <article className={'task-list'+(list.completed?' is-complete':'')} key={list.id}>
    <div className="task-list-heading"><div><h3>{list.title}</h3>{onEdit&&editableIds.includes(list.id)&&<button type="button" className="task-edit" onClick={()=>onEdit(list.id)} aria-label={"Editar tarefa: "+list.title}>Editar</button>}{list.description&&<p>{list.description}</p>}</div><span className="task-list-progress" title={list.statusMode==='individual'?'Suas tarefas':'Progresso compartilhado'}>{done}/{total}</span></div>
    <div className="task-items">{items.map(item=><label className={'task-item'+(item.done?' is-done':'')} key={item.id}>
     <input type="checkbox" checked={!!item.done} disabled={busy||!item.canComplete} onChange={e=>onToggleItem(list,item,e.target.checked)}/>
     <span><strong>{item.title}</strong>{(item.role||item.assigneeLabel||item.assignedElsewhere)&&<small>{[item.role,item.assignedElsewhere?"Atribuída a outra pessoa":item.assigneeLabel].filter(Boolean).join(" · ")}</small>}</span>
    </label>)}</div>
    <div className="task-list-footer">{list.completed?<span className="task-complete-label">✓ {list.statusMode==='individual'?'Sua lista concluída':'Lista concluída'}</span>:<span>{allDone?'Tudo pronto para concluir':`${done} de ${total} ${list.statusMode==='individual'?'suas tarefas concluídas':'tarefas concluídas'}`}</span>}{!list.completed&&list.canComplete&&<button type="button" className="task-finish" disabled={busy||!allDone} onClick={()=>onCompleteList(list)}>Concluir lista</button>}</div>
   </article>
  })}</div>}
 </section>
}
