import React, {useEffect, useRef, useState} from 'react';
import AuthShell from './auth-shell';
import './account-requests.css';

export function AccountRequestForm({submitRequest, onBack}) {
 const [busy,setBusy]=useState(false);
 const [error,setError]=useState('');
 const [message,setMessage]=useState('');
 const posting=useRef(false);

 async function submit(event) {
  event.preventDefault();
  if (posting.current) return;
  posting.current=true;
  setError('');
  setBusy(true);
  const form=event.currentTarget;
  try {
   const {message:result}=await submitRequest(Object.fromEntries(new FormData(form)));
   form.reset();
   setMessage(result);
  } catch (failure) {
   setError(failure.message);
  } finally {
   posting.current=false;
   setBusy(false);
  }
 }

 return <AuthShell><div className="auth-form account-request-form">
  <h2>Solicitar conta<span>.</span></h2>
  <p className="auth-form-description">Após a aprovação da TI, entre com o usuário e a senha que você escolher aqui.</p>
  {message ? <p role="status" className="account-request-success">{message}</p> :
   <form onSubmit={submit} aria-busy={busy}>
    <label htmlFor="request-name">Nome completo</label>
    <input id="request-name" name="name" autoComplete="name" minLength={2} maxLength={120} required disabled={busy}/>
    <label htmlFor="request-email">E-mail corporativo</label>
    <input id="request-email" name="email" type="email" autoComplete="email" maxLength={254} required disabled={busy}/>
    <label htmlFor="request-login">Usuário para o Conecta</label>
    <input id="request-login" name="login" autoComplete="username" autoCapitalize="none" spellCheck={false}
     aria-describedby="request-login-help" pattern={/[A-Za-z0-9][A-Za-z0-9._\-]{2,63}/.source} minLength={3} maxLength={64} required disabled={busy}/>
    <small id="request-login-help">Use letras sem acento, números, ponto, hífen ou sublinhado.</small>
    <label htmlFor="request-password">Nova senha para o Conecta</label>
    <input id="request-password" name="password" type="password" autoComplete="new-password"
     aria-describedby="request-password-help" minLength={12} maxLength={128} required disabled={busy}/>
    <small id="request-password-help">Use pelo menos 12 caracteres e uma senha exclusiva para o Conecta.</small>
    {error&&<p className="auth-error" role="alert">{error}</p>}
    <button className="auth-submit" type="submit" disabled={busy}>{busy?'Enviando…':'Enviar solicitação'}</button>
   </form>}
  <div className="auth-recover"><button type="button" onClick={onBack} disabled={busy}>Voltar ao login</button></div>
 </div></AuthShell>;
}

export function AccountRequests({api, groups}) {
 const [requests,setRequests]=useState(null);
 const [busy,setBusy]=useState(true);
 const [error,setError]=useState('');
 const [message,setMessage]=useState('');
 const pending=useRef(false);
 const refreshing=useRef(false);
 const revision=useRef(0);
 const activeGroups=groups.filter(group=>group.active);
 const apiRef=useRef(api);
 apiRef.current=api;

 useEffect(()=>{
  let mounted=true;
  async function loadQueue(initial=false) {
   if (pending.current||refreshing.current) return;
   refreshing.current=true;
   const startRevision=revision.current;
   try {
    const result=await apiRef.current('/api/account-requests');
    if (mounted&&revision.current===startRevision) setRequests(result.requests);
   } catch (failure) {
    if (mounted&&initial) setError(failure.message);
   } finally {
    refreshing.current=false;
    if (mounted&&initial) setBusy(false);
   }
  }
  const refreshVisible=()=>{if (!document.hidden) loadQueue()};
  loadQueue(true);
  const timer=setInterval(refreshVisible,15000);
  document.addEventListener('visibilitychange',refreshVisible);
  return ()=>{
   mounted=false;
   clearInterval(timer);
   document.removeEventListener('visibilitychange',refreshVisible);
  };
 },[]);

 async function update(action) {
  if (pending.current) return;
  pending.current=true;
  revision.current++;
  setBusy(true);
  setError('');
  setMessage('');
  try {
   if (action) {
    await api('/api/account-requests/review',action);
    setRequests(previous=>previous.filter(request=>request.id!==action.id));
    setMessage(action.decision==='approve'?'Conta aprovada. A pessoa já pode entrar no Conecta.':'Solicitação recusada.');
   } else {
    setRequests((await api('/api/account-requests')).requests);
   }
  } catch (failure) {
   setError(failure.message);
  } finally {
   pending.current=false;
   setBusy(false);
  }
 }

 return <section className="account-requests" aria-labelledby="account-requests-heading">
  <div className="section-head"><div><h1 id="account-requests-heading">Solicitações de conta<span>.</span></h1>
   <p>Confirme a identidade e o e-mail corporativo da pessoa antes de aprovar. Selecione os grupos conforme o acesso necessário.</p>
  </div><button type="button" className="ghost" disabled={busy} onClick={()=>update()}>Recarregar fila</button></div>
  {error&&<p className="auth-error" role="alert">{error}</p>}
  {message&&<p className="account-request-success" role="status">{message}</p>}
  {requests===null&&busy&&<p role="status">Carregando solicitações…</p>}
  {requests?.length===0&&<p className="empty">Nenhuma solicitação pendente.</p>}
  {requests?.map(request=><form className="account-request-card" key={request.id} onSubmit={event=>{
   event.preventDefault();
   update({id:request.id,decision:'approve',
    groups:new FormData(event.currentTarget).getAll('groups')});
  }}>
   <div><h2>{request.name}</h2><p>{request.email}</p><p>Usuário {request.login}</p>
    <time dateTime={request.createdAt}>{new Date(request.createdAt).toLocaleString('pt-BR')}</time></div>
   <fieldset disabled={busy}><legend>Grupos para esta conta</legend>
    {activeGroups.length>0?activeGroups.map(group=><label key={group.id}>
     <input type="checkbox" name="groups" value={group.name}/>{group.name}
    </label>):<p>Nenhum grupo ativo disponível.</p>}
   </fieldset>
   <div className="account-request-actions">
    <button className="primary" type="submit" disabled={busy}>Aprovar conta</button>
    <button className="ghost" type="button" disabled={busy} onClick={()=>update({id:request.id,decision:'reject'})}>Recusar solicitação</button>
   </div>
  </form>)}
 </section>;
}
