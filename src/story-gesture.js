// Classifica apenas gestos concluídos; rolamentos e toques longos não trocam o story.
export function storyGesture({startX,startY,endX,endY,duration,left,width}) {
  const dx=endX-startX, dy=endY-startY;
  if (Math.abs(dx)>=50 && Math.abs(dx)>Math.abs(dy)*1.25) return dx<0?'next':'previous';
  if (Math.abs(dx)>12 || Math.abs(dy)>12 || duration>=300 || width<=0) return null;
  return startX-left<width/2?'previous':'next';
}
