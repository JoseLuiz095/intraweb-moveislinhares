import React, {useEffect, useRef, useState} from 'react';
import {Download} from 'lucide-react';

let pending=null;
let installedInThisPage=false;

if (typeof window!=='undefined') {
 window.addEventListener('beforeinstallprompt',event=>{
  event.preventDefault();
  pending=event;
 });
 window.addEventListener('appinstalled',()=>{
  pending=null;
  installedInThisPage=true;
 });
}

function clickedBackdrop(event) {
 const dialog=event.currentTarget;
 if (event.target!==dialog) return false;
 const rect=dialog.getBoundingClientRect();
 return event.clientX<rect.left||event.clientX>rect.right||
  event.clientY<rect.top||event.clientY>rect.bottom;
}

export default function PwaInstall() {
 const help=useRef(null);
 const pressedBackdrop=useRef(false);
 const [installing,setInstalling]=useState(false);
 const [installed,setInstalled]=useState(()=>installedInThisPage||
  window.matchMedia('(display-mode: standalone)').matches||navigator.standalone===true);

 useEffect(()=>{
  const onInstalled=()=>setInstalled(true);
  window.addEventListener('appinstalled',onInstalled);
  return ()=>window.removeEventListener('appinstalled',onInstalled);
 },[]);

 function showHelp() {
  const dialog=help.current;
  if (dialog&&!dialog.open) dialog.showModal();
 }

 async function install() {
  const request=pending;
  if (!request) {
   showHelp();
   return;
  }
  pending=null;
  setInstalling(true);
  try {
   // O navegador exige que prompt() seja chamado durante o clique.
   await request.prompt();
   const {outcome}=await request.userChoice;
   if (outcome==='accepted') setInstalled(true);
   else if (!installedInThisPage) showHelp();
  } catch {
   if (!installedInThisPage) showHelp();
  } finally {
   setInstalling(false);
  }
 }

 if (installed) return null;

 return <div className="pwa-install">
  <button type="button" aria-label="Instalar Conecta" title="Instalar Conecta" onClick={install} disabled={installing}>
   <Download size={15} aria-hidden="true"/><span>Instalar Conecta</span>
  </button>
  <dialog ref={help} className="pwa-help" aria-labelledby="pwa-help-title"
   onPointerDown={event=>{pressedBackdrop.current=event.button===0&&clickedBackdrop(event)}}
   onClick={event=>{
    if (pressedBackdrop.current&&clickedBackdrop(event)) event.currentTarget.close();
    pressedBackdrop.current=false;
   }}>
   <h2 id="pwa-help-title">Instalar Conecta</h2>
   {window.isSecureContext ? <>
    <p>No Chrome ou Edge, abra o menu do navegador e procure a opção de instalar o aplicativo.</p>
    <p>No iPhone ou iPad, no Safari, toque em <strong>Compartilhar → Adicionar à Tela de Início</strong> e ative <strong>Abrir como App da Web</strong> se a opção aparecer.</p>
   </> : <p>Para instalar, acesse o endereço HTTPS do Conecta fornecido pela TI.</p>}
   <form method="dialog">
    <button type="submit" className="primary" aria-label="Fechar instruções de instalação">Fechar</button>
   </form>
  </dialog>
 </div>;
}
