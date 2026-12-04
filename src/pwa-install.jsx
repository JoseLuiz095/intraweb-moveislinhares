import React,{useState} from 'react';
import {Download,X} from 'lucide-react';
let pending=null;
if(typeof window!=='undefined')window.addEventListener('beforeinstallprompt',event=>{event.preventDefault();pending=event;window.dispatchEvent(new Event('conecta-install-ready'))});
export default function PwaInstall(){
 const [help,H]=useState(false),[installed,I]=useState(()=>typeof window!=='undefined'&&(window.matchMedia('(display-mode: standalone)').matches||navigator.standalone===true));
 async function install(){if(pending){const request=pending;pending=null;try{await request.prompt();const result=await request.userChoice;if(result.outcome==='accepted')I(true);else H(true)}catch{H(true)}}else H(x=>!x)}
 if(installed)return null;
 return <div className="pwa-install"><button type="button" title="Instalar Conecta" onClick={install}><Download size={15}/><span>Instalar Conecta</span></button>{help&&<div className="pwa-help" role="status"><button type="button" aria-label="Fechar instruções de instalação" onClick={()=>H(false)}><X size={14}/></button><p>Android/Chrome ou Edge: abra o menu do navegador e procure Instalar aplicativo.</p><p>iPhone/iPad: no Safari, toque em Compartilhar e Adicionar à Tela de Início.</p><p>A instalação depende de HTTPS e de um navegador compatível.</p></div>}</div>;
}
