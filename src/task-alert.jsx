import React,{useEffect,useRef,useState} from 'react';
import {alertedTasks,pendingTasksThroughToday,hasPendingAction} from './task-alert.js';
import {startPulseSchedule} from './pulse-schedule.js';
import './task-alert.css';

// O ciclo continua até não haver pendências, com pausa entre os avisos.
export default function TaskAlert({lists,intervalMinutes=5,durationSeconds=5,restartKey=0}){
 const [now,setNow]=useState(()=>new Date()),[show,setShow]=useState(false),[testing,setTesting]=useState(false),lastRestart=useRef(restartKey),testHideTimer=useRef(null);
 useEffect(()=>{const timer=setInterval(()=>setNow(new Date()),1000);return()=>clearInterval(timer)},[]);
 const active=pendingTasksThroughToday(lists,now).length>0||alertedTasks(lists,now).length>0;
 const duration=[1,3,5,10,15,30].includes(Number(durationSeconds))?Number(durationSeconds):5;
 const interval=[1,5,10,15,30,60].includes(Number(intervalMinutes))?Number(intervalMinutes):5;
 useEffect(()=>{if(!active){setShow(false);return}const stop=startPulseSchedule({onChange:setShow,visibleMs:duration*1000,pauseMs:interval*60000,isVisible:()=>document.visibilityState!=='hidden'});const changed=()=>stop.visibilityChanged();document.addEventListener('visibilitychange',changed);return()=>{document.removeEventListener('visibilitychange',changed);stop()}},[active,duration,interval,restartKey]);
 const anyPending=lists.some(hasPendingAction);
 useEffect(()=>{if(restartKey===lastRestart.current)return;lastRestart.current=restartKey;if(!anyPending)return;clearTimeout(testHideTimer.current);setTesting(true);testHideTimer.current=setTimeout(()=>setTesting(false),duration*1000)},[restartKey,duration,anyPending]);
 useEffect(()=>{if(!anyPending){clearTimeout(testHideTimer.current);setTesting(false)}},[anyPending]);
 useEffect(()=>()=>clearTimeout(testHideTimer.current),[]);
 if(!(active&&show)&&!testing)return null;
 return <><div className={'task-alert-border pulse-'+duration} aria-hidden="true"/><span className="sr-only" role="status" aria-live="polite">Há tarefas que precisam de atenção.</span></>;
}
