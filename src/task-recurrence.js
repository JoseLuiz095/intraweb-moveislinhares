// Trata as datas como dias civis, independentemente do fuso e de mudanças de horário.
const DAY_MS=86400000;
function parseCivilDate(value){
 if(typeof value!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(value))return null;
 const [year,month,day]=value.split('-').map(Number);
 if(year<1||month<1||month>12||day<1)return null;
 const leap=year%4===0&&(year%100!==0||year%400===0);
 const maxDay=[31,leap?29:28,31,30,31,30,31,31,30,31,30,31][month-1];
 if(day>maxDay)return null;
 // setUTCFullYear preserva anos 0001–0099, que Date.UTC interpreta como 1900–1999.
 const instant=new Date(0);
 instant.setUTCHours(0,0,0,0);
 instant.setUTCFullYear(year,month-1,day);
 return {year,month,day,ordinal:Math.floor(instant.getTime()/DAY_MS)};
}

/** Verifica a ocorrência de uma tarefa em uma data local ISO (AAAA-MM-DD). */
export function occursOn(task,date){
 const start=parseCivilDate(task?.eventDate),target=parseCivilDate(date);
 if(!start||!target||target.ordinal<start.ordinal)return false;
 const recurrence=task.recurrence;
 if(recurrence==null||recurrence.unit==='none')return target.ordinal===start.ordinal;
 if(typeof recurrence!=='object'||!Number.isSafeInteger(recurrence.interval)||recurrence.interval<1||recurrence.interval>365)return false;
 const {unit,interval}=recurrence,diff=target.ordinal-start.ordinal;
 if(unit==='days')return diff%interval===0;
 if(unit==='weeks')return diff%(interval*7)===0;
 if(unit==='months')return target.day===start.day&&((target.year-start.year)*12+target.month-start.month)%interval===0;
 if(unit==='years')return target.month===start.month&&target.day===start.day&&(target.year-start.year)%interval===0;
 return false;
}
