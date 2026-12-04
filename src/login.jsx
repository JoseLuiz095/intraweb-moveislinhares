import React,{useRef,useState} from 'react';
import {UserRound,LockKeyhole,Eye,EyeOff,ArrowRight,LoaderCircle,ShieldCheck,TriangleAlert} from 'lucide-react';
import AuthShell from './auth-shell';
export default function Login({done,onRecover,onRequestAccount}){
 const [login,L]=useState(''),[pw,P]=useState(''),[error,E]=useState(''),[show,S]=useState(false),[busy,B]=useState(false);const pending=useRef(false);
 async function submit(e){e.preventDefault();if(pending.current)return;pending.current=true;B(true);E('');try{const r=await fetch('/api/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({login,password:pw})});let data;try{data=await r.json()}catch{throw Error('Não foi possível ler a resposta do servidor.')}if(!r.ok)throw Error(data.error||'Falha de comunicação.');done(data)}catch(x){E(x.message)}finally{pending.current=false;B(false)}}
 return <AuthShell><form className="auth-form" onSubmit={submit} aria-busy={busy}>
  <div className="auth-form-kicker"><span/> BEM-VINDO AO CONECTA</div><h2>Que bom ter<br/>você por aqui<span>.</span></h2><p className="auth-form-description">Entre com seu usuário e senha para começar.</p>
  <label htmlFor="conecta-login">Usuário</label><div className="auth-input"><UserRound size={19} aria-hidden="true"/><input id="conecta-login" name="username" required disabled={busy} value={login} onChange={e=>L(e.target.value)} autoComplete="username" autoCapitalize="none" spellCheck={false} placeholder="Seu usuário"/></div>
  <label htmlFor="conecta-password">Senha</label><div className="auth-input"><LockKeyhole size={19} aria-hidden="true"/><input id="conecta-password" name="password" required disabled={busy} type={show?'text':'password'} value={pw} onChange={e=>P(e.target.value)} autoComplete="current-password" placeholder="Sua senha"/><button type="button" disabled={busy} aria-label={show?'Ocultar senha':'Mostrar senha'} aria-pressed={show} onClick={()=>S(x=>!x)}>{show?<EyeOff size={19}/>:<Eye size={19}/>}</button></div>
  <div className="auth-recover account-auth-links"><button type="button" disabled={busy} onClick={onRecover}>Esqueci minha senha</button>{onRequestAccount&&<button type="button" disabled={busy} onClick={onRequestAccount}>Solicitar conta</button>}</div>
  {error&&<div className="auth-error" role="alert"><TriangleAlert size={18}/><span>{error}</span></div>}
  <button className="auth-submit" type="submit" disabled={busy}><span>{busy?'Entrando...':'Entrar no Conecta'}</span>{busy?<LoaderCircle className="login-spinner" size={20}/>:<ArrowRight size={20}/>}</button>
  <div className="auth-help"><ShieldCheck size={19}/><p>Precisa de ajuda com seu acesso?<br/><strong>Fale com a equipe de TI.</strong></p></div>
 </form></AuthShell>;
}
