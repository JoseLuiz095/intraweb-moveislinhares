export function popularAccess(access,activity,limit=4){return access.filter(a=>activity[a.id]?.opens>0&&!activity[a.id]?.favorite).sort((a,b)=>(activity[b.id]?.opens||0)-(activity[a.id]?.opens||0)).slice(0,limit)}
export function organizeAccess(access,activity,{filter='',query=''}={}){
 const text=query.trim().toLocaleLowerCase('pt-BR');
 const matched=access.filter(a=>`${a.name} ${a.category||''} ${a.description||''}`.toLocaleLowerCase('pt-BR').includes(text)&&(!filter||filter==='Todos'||a.type===filter||(filter==='Favoritos'&&activity[a.id]?.favorite)));
 const showPopular=!text&&(!filter||filter==='Todos');
 const popular=showPopular?popularAccess(access,activity):[];
 const ids=new Set(popular.map(x=>x.id));
 const remaining=showPopular&&!filter?matched.filter(x=>!ids.has(x.id)):matched;
 return {popular,remaining,showPopular};
}
