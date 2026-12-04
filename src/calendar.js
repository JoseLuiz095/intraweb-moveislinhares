export function localDateKey(date){return [date.getFullYear(),String(date.getMonth()+1).padStart(2,'0'),String(date.getDate()).padStart(2,'0')].join('-')}
export function calendarCells(year,month){const first=new Date(year,month,1).getDay();const total=new Date(year,month+1,0).getDate();return [...Array(first).fill(null),...Array.from({length:total},(_,i)=>i+1)]}
export function monthKey(year,month){return `${year}-${String(month+1).padStart(2,'0')}`}
export function monthEvents(posts,year,month){const prefix=monthKey(year,month)+'-';return posts.filter(p=>typeof p.eventDate==='string'&&p.eventDate.startsWith(prefix)).sort((a,b)=>a.eventDate.localeCompare(b.eventDate)||String(a.time||'99:99').localeCompare(String(b.time||'99:99'))||(Number(!!b.task)-Number(!!a.task))||(a.task?String(b.createdAt||'').localeCompare(String(a.createdAt||'')):0)||String(a.title).localeCompare(String(b.title),'pt-BR'))}
// Um mesmo dia pode conter os três tipos de itens.
export function eventKindsByDate(events,userId){
 const result=new Map();
 for(const item of events){
  if(!item.eventDate)continue;
  const kind=item.personal?'personal':item.calendarOnly?'event':'post';
  const kinds=result.get(item.eventDate)||[];
  if(!kinds.includes(kind))kinds.push(kind);
  if(userId&&(item.createdBy===userId||item.ownerId===userId)&&!kinds.includes('own'))kinds.push('own');
  result.set(item.eventDate,kinds);
 }
 return result;
}
