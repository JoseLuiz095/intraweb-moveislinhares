// Os períodos representam janelas móveis desde a publicação.
export function filterStories(stories,period='24h',now=Date.now()){
 const durations={'24h':24*60*60*1000,'48h':48*60*60*1000,'7d':7*24*60*60*1000};
 const windowMs=durations[period];
 return stories.filter(story=>{
  const published=Date.parse(story.publishedAt),expires=Date.parse(story.expiresAt);
  if(!Number.isFinite(published)||!Number.isFinite(expires)||published>now||expires<=now)return false;
  return windowMs===undefined || now-published<=windowMs;
 });
}
