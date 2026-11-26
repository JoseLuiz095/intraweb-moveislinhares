import React,{useEffect,useRef,useState} from 'react';
import {localDateKey} from './calendar';
import './task-editor.css';

const createId=()=>globalThis.crypto?.randomUUID?.()||`${Date.now().toString(36)}-${Math.random().toString(36).slice(2)}`;
const freshItem=()=>({id:createId(),title:'',role:'',users:[]});
const normalize=(item,isAdmin)=>({
 id:item?.id||createId(),title:item?.title||'',body:item?.body||'',eventDate:item?.eventDate||localDateKey(new Date()),
 recurrence:{unit:item?.recurrence?.unit||'none',interval:item?.recurrence?.interval||1},
 statusMode:item?.statusMode||'individual',audienceMode:item?.audienceMode||(item?.group?'group':(item?.users?.length||isAdmin)?'users':'group'),group:item?.group||'',users:[...(item?.users||[])],
 items:item?.items?.length?item.items.map(x=>({...x,role:x.role||'',users:[...(x.users||[])]})):[freshItem()],active:item?.active!==false,
});

/* Os grupos e usuários já vêm filtrados pelo servidor. O servidor também valida o escopo ao salvar. */
export default function TaskEditor({item,groups=[],users=[],isAdmin=false,onSave,onClose}){
 const [value,setValue]=useState(()=>normalize(item,isAdmin));
 const [error,setError]=useState(''),[saving,setSaving]=useState(false);
 const modal=useRef(null),closeRef=useRef(onClose),savingRef=useRef(saving);
 closeRef.current=onClose;savingRef.current=saving;
 const idTitle=`task-title-${value.id}`,idDate=`task-date-${value.id}`;
 useEffect(()=>{
  const root=modal.current,prior=document.activeElement;
  const controls=()=>[...root.querySelectorAll('button:not([disabled]),input:not([disabled]):not([type=hidden]),select:not([disabled]),textarea:not([disabled]),summary,[tabindex]:not([tabindex="-1"])')].filter(x=>x.getClientRects().length);
  root.querySelector('input')?.focus();
  function key(e){if(e.key==='Escape'&&!savingRef.current){e.preventDefault();closeRef.current();return}if(e.key!=='Tab')return;const c=controls();if(!c.length){e.preventDefault();return}if(e.shiftKey&&(document.activeElement===c[0]||!root.contains(document.activeElement))){e.preventDefault();c[c.length-1].focus()}else if(!e.shiftKey&&document.activeElement===c[c.length-1]){e.preventDefault();c[0].focus()}}
  document.addEventListener('keydown',key);return()=>{document.removeEventListener('keydown',key);if(prior?.isConnected)prior.focus()};
 },[]);
 const activeGroups=groups.filter(g=>g.active!==false),activeUsers=users.filter(u=>u.active!==false);
 const listEligible=isAdmin?activeUsers:activeUsers.filter(u=>value.group&&(u.groups||[]).includes(value.group));
 const inAudience=u=>value.users.includes(u.id)||(value.audienceMode==='group'&&!!value.group&&(u.groups||[]).includes(value.group));
 const eligible=listEligible.filter(inAudience);
 const invalidListUsers=value.users.filter(id=>!listEligible.some(u=>u.id===id));
 const setField=(key,next)=>setValue(current=>({...current,[key]:next}));
 const updateItem=(id,change)=>setValue(current=>({...current,items:current.items.map(x=>x.id===id?{...x,...change}:x)}));
 const toggle=(values,id)=>values.includes(id)?values.filter(x=>x!==id):[...values,id];
 async function submit(e){
  e.preventDefault();
  const recurrence=value.recurrence;
  if(!value.title.trim()){setError('Informe o título da lista.');return}
  if(!value.eventDate){setError('Informe a data de início da lista.');return}
  if(!isAdmin&&!value.group){setError('Selecione um dos grupos que você gerencia.');return}
  if(value.audienceMode==='group'&&!value.group){setError('Selecione o grupo para distribuir a lista.');return}
  if(value.audienceMode==='users'&&!value.users.length){setError('Selecione ao menos um usuário para receber esta lista.');return}
  if(invalidListUsers.length){setError('Há usuários selecionados fora do grupo escolhido ou indisponíveis. Ajuste o público da lista antes de salvar.');return}
  if(recurrence.unit!=='none'&&(!Number.isInteger(Number(recurrence.interval))||Number(recurrence.interval)<1||Number(recurrence.interval)>365)){setError('O intervalo de recorrência deve ser um número inteiro entre 1 e 365.');return}
  if(!value.items.length||value.items.some(x=>!x.title.trim())){setError('Adicione pelo menos uma tarefa e preencha o nome de cada uma.');return}
  if(value.items.some(x=>x.users.some(id=>!eligible.some(u=>u.id===id)))){setError('Há responsáveis de tarefas que não pertencem mais ao público da lista. Ajuste os responsáveis destacados.');return}
  const payload={...value,title:value.title.trim(),body:value.body.trim(),recurrence:{unit:recurrence.unit,interval:recurrence.unit==='none'?1:Number(recurrence.interval)},items:value.items.map(x=>({...x,title:x.title.trim(),role:x.role.trim()}))};
  setError('');setSaving(true);
  try{const result=await onSave(payload);if(result===false)throw new Error('Não foi possível salvar a lista.');onClose()}catch(err){setError(err?.message||'Não foi possível salvar a lista. Tente novamente.')}finally{setSaving(false)}
 }
 return <div className="overlay task-editor-overlay" onClick={()=>{if(!saving)onClose()}}>
  <form ref={modal} className="modal task-editor" role="dialog" aria-modal="true" aria-labelledby={idTitle} onClick={e=>e.stopPropagation()} onSubmit={submit}>
   <button type="button" className="close" onClick={onClose} disabled={saving} aria-label="Fechar">×</button>
   <span className="eyebrow">CALENDÁRIO · TAREFAS</span>
   <h2 id={idTitle}>{item?.id?'Editar lista de tarefas':'Nova lista de tarefas'}</h2>
   <p className="task-editor-intro">Organize as atividades, escolha o público e defina como a lista será concluída.</p>
   <div className="task-editor-grid">
    <label className="task-full">Título da lista *<input autoComplete="off" required maxLength={200} value={value.title} onChange={e=>setField('title',e.target.value)} placeholder="Ex.: Rotina de abertura da loja"/></label>
    <label>Data de início *<input id={idDate} type="date" required value={value.eventDate} onChange={e=>setField('eventDate',e.target.value)}/></label>
    <label>Status da lista<select value={value.active?'active':'inactive'} onChange={e=>setField('active',e.target.value==='active')}><option value="active">Ativa</option><option value="inactive">Inativa</option></select></label>
    <label>Repetição<select value={value.recurrence.unit} onChange={e=>setField('recurrence',{...value.recurrence,unit:e.target.value})}><option value="none">Não repetir</option><option value="days">A cada dia(s)</option><option value="weeks">A cada semana(s)</option><option value="months">A cada mês(es)</option><option value="years">A cada ano(s)</option></select></label>
    {value.recurrence.unit!=='none'&&<label>Intervalo *<input type="number" min="1" max="365" step="1" required value={value.recurrence.interval} onChange={e=>setField('recurrence',{...value.recurrence,interval:e.target.value})}/><small>Quantas unidades entre cada repetição.</small></label>}
    <label className="task-full">Detalhes <span className="task-optional">Opcional</span><textarea rows="3" maxLength={3000} value={value.body} onChange={e=>setField('body',e.target.value)} placeholder="Acrescente orientações para a equipe"/></label>
    <label className="task-full">Como concluir as tarefas<select value={value.statusMode} onChange={e=>setField('statusMode',e.target.value)}><option value="individual">Individual · cada pessoa marca a sua</option><option value="shared">Compartilhada · a conclusão vale para todos</option></select><small>A opção vale para cada tarefa desta lista.</small></label>
   </div>
   <section className="task-editor-section" aria-labelledby="task-audience-heading">
    <h3 id="task-audience-heading">Público da lista</h3>
    <p>Defina quem receberá a lista e as tarefas que serão distribuídas.</p>
    <label>Grupo {isAdmin?'(opcional para usuários específicos)':'*'}<select value={value.group} required={!isAdmin} onChange={e=>setField('group',e.target.value)}><option value="">{isAdmin?'Sem grupo':'Selecione um grupo'}</option>{activeGroups.map(g=><option key={g.id} value={g.name}>{g.name}</option>)}</select><small>{!isAdmin?'O grupo escolhido define seu escopo de gestão.':'O grupo é necessário quando a lista for para todo o grupo.'}</small></label>
    <fieldset className="task-audience-mode"><legend>Distribuir lista para *</legend><label className="task-check"><input type="radio" name={`audience-${value.id}`} checked={value.audienceMode==='group'} onChange={()=>setField('audienceMode','group')}/> Todo o grupo</label><label className="task-check"><input type="radio" name={`audience-${value.id}`} checked={value.audienceMode==='users'} onChange={()=>setField('audienceMode','users')}/> Usuários específicos</label></fieldset>
    <details className="task-picker" open={value.audienceMode==='users'?true:undefined}><summary>{value.audienceMode==='users'?'Selecionar usuários específicos *':'Adicionar usuários específicos (opcional)'} <span>{value.users.length} selecionado(s)</span></summary>
     <div className="task-picker-choices">{listEligible.length?listEligible.map(u=><label className="task-check" key={u.id}><input type="checkbox" checked={value.users.includes(u.id)} onChange={()=>setField('users',toggle(value.users,u.id))}/>{u.name}</label>):<p>{!isAdmin&&!value.group?'Selecione primeiro um grupo.':'Nenhum usuário disponível neste grupo.'}</p>}</div>
    </details>
    {invalidListUsers.length>0&&<div className="task-invalid-assignees" role="alert">A mudança de grupo manteve {invalidListUsers.length} usuário(s) selecionado(s) fora do público permitido ou indisponível. Revise a seleção antes de salvar. <button type="button" onClick={()=>setField('users',value.users.filter(id=>!invalidListUsers.includes(id)))}>Remover seleção inválida</button></div>}
   </section>
   <section className="task-editor-section" aria-labelledby="task-items-heading">
    <div className="task-items-header"><div><h3 id="task-items-heading">Tarefas da lista</h3><p>Cada atividade pode ter responsáveis específicos.</p></div><span>{value.items.length}/100</span></div>
    <div className="task-editor-items">{value.items.map((entry,index)=>{
     const invalid=entry.users.filter(id=>!eligible.some(u=>u.id===id));
     return <fieldset className="task-item-editor" key={entry.id}>
      <legend>Tarefa {index+1}</legend>
      <div className="task-item-heading"><strong>Atividade {index+1}</strong><button type="button" className="task-remove-item" disabled={value.items.length===1||saving} onClick={()=>setField('items',value.items.filter(x=>x.id!==entry.id))} aria-label={`Remover tarefa ${index+1}`}>Remover</button></div>
      <label>Nome da tarefa *<input required maxLength={200} value={entry.title} onChange={e=>updateItem(entry.id,{title:e.target.value})} placeholder="Ex.: Conferir abertura do caixa"/></label>
      <label>Função <span className="task-optional">Opcional</span><input maxLength={150} value={entry.role} onChange={e=>updateItem(entry.id,{role:e.target.value})} placeholder="Ex.: Caixa ou gerente"/><small>Identificação visual; selecione as pessoas responsáveis abaixo.</small></label>
      <details className="task-picker"><summary>Responsáveis específicos <span>{entry.users.length?`${entry.users.length} selecionado(s)`:'Todo o público'}</span></summary>
       <p>Todos no público da lista podem visualizar. Sem responsáveis selecionados, todos podem concluir; com responsáveis selecionados, somente eles podem concluir.</p>
       <div className="task-picker-choices">{eligible.length?eligible.map(u=><label className="task-check" key={u.id}><input type="checkbox" checked={entry.users.includes(u.id)} onChange={()=>updateItem(entry.id,{users:toggle(entry.users,u.id)})}/>{u.name}</label>):<p>Selecione primeiro o grupo ou as pessoas da lista.</p>}</div>
       {invalid.length>0&&<div className="task-invalid-assignees" role="alert">Há responsáveis fora do público atual. <button type="button" onClick={()=>updateItem(entry.id,{users:entry.users.filter(id=>!invalid.includes(id))})}>Remover seleção inválida</button></div>}
      </details>
     </fieldset>
    })}</div>
    <button type="button" className="task-add-item" disabled={value.items.length>=100||saving} onClick={()=>setField('items',[...value.items,freshItem()])}>＋ Adicionar tarefa</button>
   </section>
   {error&&<div className="task-editor-error" role="alert">{error}</div>}
   <div className="actions task-editor-actions"><button type="button" onClick={onClose} disabled={saving}>Cancelar</button><button type="submit" className="primary" disabled={saving}>{saving?'Salvando...':'Salvar lista'}</button></div>
  </form>
 </div>
}
