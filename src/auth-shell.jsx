import React,{useEffect,useState} from 'react';
import {LazyMotion,m,domAnimation,useReducedMotion} from 'motion/react';
import {LayoutGrid,MessagesSquare,CalendarDays,Pause,Play,ArrowUpRight} from 'lucide-react';
import logo from './assets/linhares-oficial.png';
import './auth-shell.css';

export default function AuthShell({children}){
 const reduced=useReducedMotion();
 const [paused,setPaused]=useState(false),[visible,setVisible]=useState(true);
 useEffect(()=>{const update=()=>setVisible(!document.hidden);update();document.addEventListener('visibilitychange',update);return()=>document.removeEventListener('visibilitychange',update)},[]);
 const running=!reduced&&!paused&&visible;
 const entry=reduced?{}:{initial:{opacity:0,y:8},animate:{opacity:1,y:0},transition:{duration:.28,ease:[.22,1,.36,1]}};
 return <LazyMotion features={domAnimation}><div className="auth-page">
  <header className="auth-header"><img src={logo} alt="Móveis Linhares — lugar de gente feliz"/><div className="auth-header-label"><span>conecta<span className="brand-period">.</span></span><small>PORTAL INTERNO</small></div></header>
  <main className="auth-layout">
   <section className={'auth-hero '+(running?'motion-on':'motion-paused')} aria-label="Conheça o Conecta">
    <m.div className="auth-hero-copy" {...entry}><span className="auth-eyebrow"><span/> NOSSA GENTE, MAIS PERTO</span><h1>Seu dia.<br/>Suas conexões.<br/><strong>Um só lugar<span>.</span></strong></h1><p>Um espaço para facilitar a rotina,<br className="desktop-break"/> compartilhar e fazer acontecer.</p></m.div>
    <div className="connection-scene" aria-hidden="true">
     <svg className="connection-lines" viewBox="0 0 520 245" fill="none"><path d="M115 55C180 55 170 125 260 125S350 55 405 55M260 125C260 172 275 205 365 205M115 55C50 55 45 205 130 205H365"/><path className="connection-signal" d="M115 55C180 55 170 125 260 125S350 55 405 55M260 125C260 172 275 205 365 205"/></svg>
     <div className="connection-node node-access"><span><LayoutGrid/></span><div><b>Seus acessos</b><small>Tudo à mão</small></div></div>
     <div className="connection-center"><span className="connection-smile"/><b>conecta<span>.</span></b></div>
     <div className="connection-node node-mural"><span><MessagesSquare/></span><div><b>Nosso mural</b><small>Mais proximidade</small></div></div>
     <div className="connection-node node-agenda"><span><CalendarDays/></span><div><b>Sua agenda</b><small>Um dia organizado</small></div></div>
     <span className="scene-spark spark-one"/><span className="scene-spark spark-two"/>
    </div>
    <div className="auth-hero-bottom"><span>Móveis Linhares.<br/><strong>Conectando quem faz acontecer.</strong></span>{!reduced&&<button className="animation-toggle" type="button" aria-pressed={paused} aria-label={paused?'Retomar animação':'Pausar animação'} onClick={()=>setPaused(x=>!x)}>{paused?<Play size={14}/>:<Pause size={14}/>}</button>}</div>
   </section>
   <section className="auth-form-side" aria-label="Acesso ao Conecta"><m.div className="auth-form-content" {...entry}>{children}</m.div><footer className="auth-footer"><span>© {new Date().getFullYear()} Móveis Linhares</span><a href="https://www.moveislinhares.com.br/" target="_blank" rel="noopener noreferrer">Nosso site <ArrowUpRight size={13}/></a></footer></section>
  </main>
 </div></LazyMotion>;
}
