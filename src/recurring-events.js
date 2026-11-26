import {occursOn} from './task-recurrence.js';

/**
 * Projeta somente as ocorrências no mês solicitado (mês de 0 a 11).
 * O id da ocorrência é distinto do id persistido da série. Para editar a série,
 * use sourceId e sourceEventDate; eventDate indica a data da ocorrência exibida.
 * Registros legados sem recurrence são eventos únicos.
 */
export function projectRecurringEvents(items,year,month){
 if(!Array.isArray(items)||!Number.isInteger(year)||year<1||year>9999||!Number.isInteger(month)||month<0||month>11)return [];
 const leap=year%4===0&&(year%100!==0||year%400===0);
 const count=[31,leap?29:28,31,30,31,30,31,31,30,31,30,31][month];
 const prefix=`${String(year).padStart(4,'0')}-${String(month+1).padStart(2,'0')}`;
 const result=[],seen=new Set();
 for(let day=1;day<=count;day++){
  const eventDate=`${prefix}-${String(day).padStart(2,'0')}`;
  for(const item of items){
   if(!item||item.id==null||item.id===''||!occursOn(item,eventDate))continue;
   const sourceId=item.id;
   // O tipo evita colisão entre um evento comum e um compromisso privado
   // que porventura tenham o mesmo identificador persistido.
   const id='occurrence:'+JSON.stringify([item.personal?'personal':'event',sourceId,eventDate]);
   if(seen.has(id))continue;
   seen.add(id);
   result.push({...item,id,sourceId,sourceEventDate:item.eventDate,eventDate});
  }
 }
 return result;
}
