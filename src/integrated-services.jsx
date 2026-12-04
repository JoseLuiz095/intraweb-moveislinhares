import React,{useState} from 'react';
import './integrated-services.css';
import {Mail,MessagesSquare} from 'lucide-react';
const targets=[{id:'email',name:'E-mail',host:'correio.moveislinhares.com.br'},{id:'chat',name:'Rocket.Chat',host:'mlchat.moveislinhares.com.br'}];
export function availableServices(access=[]){
 return targets.map(service=>({...service,access:access.find(item=>{try{const url=new URL(item.address);return item.type==='Web' && url.protocol==='https:' && url.hostname.toLowerCase()===service.host && (!url.port||url.port==='443') && !url.username && !url.password}catch{return false}})||{id:'builtin-'+service.id,name:service.name,type:'Web',address:'https://'+service.host,builtIn:true}}));
}
export default function IntegratedServices({access,onOpen}){
 const [selected,setSelected]=useState(null);
 const items=availableServices(access);
 const active=items.find(item=>item.host===selected && item.access);
 return <section className="integrated-services"><div className="page-head"><div><span className="eyebrow">ESPAÇO DE TRABALHO</span><h1>Serviços<span>.</span></h1><p>Acesse os serviços com as credenciais de cada sistema.</p></div></div><div className="service-list">{items.map(item=><article key={item.host} className="service-card"><h2 className="service-title"><span>{item.host.startsWith('correio')?<Mail size={21}/>:<MessagesSquare size={21}/>}</span>{item.name}</h2>{item.access?<div className="service-actions"><button className="primary" type="button" onClick={()=>{setSelected(item.host);onOpen(item.access)}}>Abrir no Conecta</button><a href={item.access.address} target="_blank" rel="noopener noreferrer" onClick={()=>onOpen(item.access)}>Abrir em nova aba ↗</a></div>:<p>Não disponibilizado para seu usuário. Consulte a TI.</p>}</article>)}</div>{active&&<div className="service-frame"><div className="service-frame-heading"><h2>{active.name}</h2><button type="button" onClick={()=>setSelected(null)}>Fechar</button></div><p>Se a página não carregar, use “Abrir em nova aba”. A incorporação depende das configurações do serviço e do navegador.</p><iframe title={active.name} src={active.access.address} referrerPolicy="no-referrer" /></div>}</section>;
}
