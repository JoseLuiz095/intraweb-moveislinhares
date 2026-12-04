// Mostra por visibleMs, aguarda pauseMs e repete; não perde avisos com a aba oculta.
export function startPulseSchedule({onChange,visibleMs,pauseMs,setTimer=setTimeout,clearTimer=clearTimeout,now=Date.now,isVisible=()=>true}){
 let timer=null,stopped=false,phase='idle',nextShowAt=0;
 function clear(){if(timer!==null){clearTimer(timer);timer=null}}
 function show(){
  if(stopped)return;clear();
  if(!isVisible()){phase='waiting';return}
  phase='visible';onChange(true);timer=setTimer(hide,visibleMs);
 }
 function hide(){if(stopped)return;clear();phase='pause';onChange(false);nextShowAt=now()+pauseMs;timer=setTimer(show,pauseMs)}
 function visibilityChanged(){
  if(stopped)return;
  if(!isVisible()){
   if(phase==='visible'){clear();phase='waiting';onChange(false)}
   return;
  }
  if(phase==='waiting'||(phase==='pause'&&now()>=nextShowAt))show();
 }
 show();
 const stop=()=>{stopped=true;clear()};stop.visibilityChanged=visibilityChanged;return stop;
}
