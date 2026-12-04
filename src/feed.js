import {localDateKey} from './calendar.js';
export function filterPosts(posts,{period='all',start='',end='',query='',today=new Date()}){
 const until=localDateKey(today);let lower='';
 if(period==='7'||period==='30'){const d=new Date(today);d.setDate(d.getDate()-(Number(period)-1));lower=localDateKey(d)}
 return posts.filter(p=>{const text=((p.title||'')+' '+(p.body||'')).toLocaleLowerCase('pt-BR');if(!text.includes(query.trim().toLocaleLowerCase('pt-BR')))return false;if(period==='all')return true;const date=new Date(p.publishedAt||p.createdAt);if(Number.isNaN(date.getTime()))return false;const day=localDateKey(date);return period==='custom'?(!start||day>=start)&&(!end||day<=end):day>=lower&&day<=until});
}
// Mesmo período móvel usado pelos stories; posts legados usam createdAt.
export function filterPostsByWindow(posts,{period='24h',query='',now=Date.now()}={}){
 const durations={'24h':24*60*60*1000,'48h':48*60*60*1000,'7d':7*24*60*60*1000,'15d':15*24*60*60*1000,'30d':30*24*60*60*1000,'60d':60*24*60*60*1000,'90d':90*24*60*60*1000};
 const windowMs=durations[period];
 const term=query.trim().toLocaleLowerCase('pt-BR');
 return posts.filter(p=>{
  if(!((p.title||'')+' '+(p.body||'')).toLocaleLowerCase('pt-BR').includes(term))return false;
  if(period==='all')return true;
  if(windowMs===undefined)return false;
  const published=Date.parse(p.publishedAt||p.createdAt);
  return Number.isFinite(published)&&published<=now&&now-published<=windowMs;
 });
}
