// O histórico visual fica restrito ao usuário e ao navegador atuais.
const keyFor=userId=>'conecta-stories-vistos:'+String(userId);
export function readViewed(storage,userId){
 try{const ids=JSON.parse(storage.getItem(keyFor(userId))||'[]');return Array.isArray(ids)?ids.filter(x=>typeof x==='string').slice(-500):[]}catch{return []}
}
export function storeViewed(storage,userId,ids){
 try{storage.setItem(keyFor(userId),JSON.stringify(ids.slice(-500)));return true}catch{return false}
}
