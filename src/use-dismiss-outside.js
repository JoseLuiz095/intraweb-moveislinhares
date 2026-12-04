import {useEffect,useRef} from 'react';

export function useDismissOutside(panel,enabled,dismiss,trigger) {
 const callback=useRef(dismiss);
 callback.current=dismiss;
 useEffect(()=>{
  if (!enabled||typeof document==='undefined') return;
  let frameCheck;
  function outside(target) {
   if (panel.current&&!panel.current.contains(target)&&!trigger?.current?.contains(target)) {
    callback.current();
   }
  }
  function pointerDown(event) {
   if (event.button===0) outside(event.target);
  }
  function windowBlur() {
   // O iframe de outro domínio recebe o clique sem propagá-lo ao Conecta.
   frameCheck=setTimeout(()=>{
    const focused=document.activeElement;
    if (focused?.tagName==='IFRAME') outside(focused);
   },0);
  }
  document.addEventListener('pointerdown',pointerDown,true);
  if (typeof window!=='undefined') window.addEventListener('blur',windowBlur);
  return ()=>{
   clearTimeout(frameCheck);
   document.removeEventListener('pointerdown',pointerDown,true);
   if (typeof window!=='undefined') window.removeEventListener('blur',windowBlur);
  };
 },[panel,enabled,trigger]);
}
