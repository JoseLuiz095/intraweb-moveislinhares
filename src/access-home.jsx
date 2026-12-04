import React,{useState} from 'react';
import {accessSections} from './access-ui';
import {CardDragHandle} from './card-grid';
import Chevron from './chevron';
import {PagedAccesses} from './pagination';
import './access-home.css';

const types=['Web','Programa instalado','Pasta de rede','Acesso remoto','Terminal Server'];
export function AccessHome({access,activity,renderItem,tools}) {
 const [favoritesOpen,setFavoritesOpen]=useState(true);
 const [remainingOpen,setRemainingOpen]=useState(true);
 const [query,setQuery]=useState('');
 const [filter,setFilter]=useState('');
 const {favorites,remaining}=accessSections(access,activity,{filter,query});
 return <section>
  <div className="section-head"><div><span className="eyebrow">SEU ESPAÇO</span><h2>Meus acessos <span className="count">{access.length}</span></h2></div><CardDragHandle/></div>
  <p className="sub">Tudo o que você precisa para começar.</p>{tools}
  <div className="access-section-heading"><div className="row-label popular-heading"><span>★ FAVORITOS</span><small>Acessos marcados com estrela</small></div><button className="access-section-toggle" type="button" aria-expanded={favoritesOpen} aria-controls="favorite-access-rail" title={favoritesOpen?'Minimizar favoritos':'Expandir favoritos'} aria-label={favoritesOpen?'Minimizar favoritos':'Expandir favoritos'} onClick={()=>setFavoritesOpen(value=>!value)}><Chevron direction={favoritesOpen?'up':'down'}/></button></div>
  <div id="favorite-access-rail" hidden={!favoritesOpen}>{favorites.length?<div className="popular-carousel">{favorites.map(renderItem)}</div>:<p className="popular-empty">Marque a estrela de um acesso para adicioná-lo aos favoritos.</p>}</div>
  <div className="access-section-heading remaining-heading"><div className="row-label all-label">DEMAIS ACESSOS <span className="access-section-count">{remaining.length}</span></div><button className="access-section-toggle" type="button" aria-expanded={remainingOpen} aria-controls="remaining-accesses" title={remainingOpen?'Minimizar demais acessos':'Expandir demais acessos'} aria-label={remainingOpen?'Minimizar demais acessos':'Expandir demais acessos'} onClick={()=>setRemainingOpen(value=>!value)}><Chevron direction={remainingOpen?'up':'down'}/></button></div>
  <div id="remaining-accesses" hidden={!remainingOpen}><div className="toolbar"><div className="search"><span>⌕</span><input aria-label="Buscar demais acessos" value={query} onChange={e=>setQuery(e.target.value)} placeholder="Buscar nos demais acessos..."/></div><select value={filter} onChange={e=>setFilter(e.target.value)} aria-label="Filtrar demais acessos"><option value="">Demais acessos</option>{types.map(x=><option key={x}>{x}</option>)}</select></div>{remaining.length?<PagedAccesses key={query+'|'+filter} items={remaining} renderItem={renderItem}/>:<div className="empty">Nenhum acesso encontrado.</div>}</div>
 </section>;
}
