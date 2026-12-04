import React,{useEffect,useState} from 'react';
import './service-tabs.css';

// Mantém a mesma instância da página enquanto o usuário alterna entre módulos.
// A lista recebida já deve conter somente serviços autorizados.
export default function ServiceTabs({active,services,renderPanel}){
 const allowed=services.map(s=>s.id),signature=JSON.stringify(allowed);
 const [visited,V]=useState(()=>allowed.includes(active)?[active]:[]);
 const opened=[...new Set([...visited,...(allowed.includes(active)?[active]:[])])].filter(id=>allowed.includes(id));
 useEffect(()=>{V(previous=>{const next=[...new Set([...previous,...(allowed.includes(active)?[active]:[])])].filter(id=>allowed.includes(id));return JSON.stringify(previous)===JSON.stringify(next)?previous:next})},[active,signature]);
 return <div className="service-tabs" hidden={!allowed.includes(active)}>
  {opened.map(id=><section key={id} className="service-panel"
    aria-label={services.find(service=>service.id===id)?.label}
    hidden={active!==id}>{renderPanel(id)}</section>)}
 </div>;
}
