export function nextPopularLimit(current){return current>=10?3:current+1}
export function popularAccess(access,activity,limit=5){
 return access.filter(a=>Number(activity[a.id]?.opens)>0&&!activity[a.id]?.favorite).sort((a,b)=>{
  const count=(Number(activity[b.id]?.opens)||0)-(Number(activity[a.id]?.opens)||0);
  if(count)return count;
  const recency=(Date.parse(activity[b.id]?.lastOpened)||0)-(Date.parse(activity[a.id]?.lastOpened)||0);
  return recency||String(a.name||a.id).localeCompare(String(b.name||b.id),'pt-BR',{numeric:true});
 }).slice(0,limit===Infinity?undefined:Math.max(1,Math.min(10,Number.isInteger(limit)?limit:5)));
}
export function organizeAccess(access,activity,{filter='',query='',popularLimit=5}={}){
 const text=query.trim().toLocaleLowerCase('pt-BR');
 const matched=access.filter(a=>`${a.name} ${a.category||''} ${a.description||''}`.toLocaleLowerCase('pt-BR').includes(text)&&(!filter||filter==='Todos'||a.type===filter||(filter==='Favoritos'&&activity[a.id]?.favorite)));
 const showPopular=!text&&(!filter||filter==='Todos');
 const popular=showPopular?popularAccess(access,activity,popularLimit):[];
 const ids=new Set(popular.map(x=>x.id));
 const remaining=showPopular&&!filter?matched.filter(x=>!ids.has(x.id)):matched;
 return {popular,remaining,showPopular};
}

// A busca e os filtros pertencem apenas à seção de demais acessos.
export function accessSections(access,activity,{filter='',query=''}={}){
 const favorites=access.filter(item=>activity[item.id]?.favorite);
 const text=query.trim().toLocaleLowerCase('pt-BR');
 const remaining=access.filter(item=>!activity[item.id]?.favorite)
  .filter(item=>`${item.name} ${item.category||''} ${item.description||''}`.toLocaleLowerCase('pt-BR').includes(text))
  .filter(item=>!filter||item.type===filter);
 return {favorites,remaining};
}
