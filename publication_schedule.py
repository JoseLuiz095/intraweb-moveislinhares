"""Regras de início e duração de publicações, compartilhadas com a prévia."""
from datetime import datetime, timedelta, timezone

def parse_start(value):
 if value in (None, ''):return None
 if not isinstance(value,str) or len(value)>64:raise ValueError('Data de início inválida.')
 try:dt=datetime.fromisoformat(value.replace('Z','+00:00'))
 except ValueError:raise ValueError('Data de início inválida.')
 if dt.tzinfo is None or dt.utcoffset() is None:raise ValueError('Informe data e hora com fuso horário.')
 return dt.astimezone(timezone.utc)

def apply(item, old, kind, now=None):
 now=now or datetime.now(timezone.utc); old=old or {}
 start=parse_start(item.get('displayStartAt'))
 item['displayStartAt']=start.isoformat() if start else None
 if not item.get('published'):
  item['publishedAt']=None
  if kind=='stories':item['expiresAt']=None
  return
 old_start=parse_start(old.get('displayStartAt'))
 if start:
  published=start
 elif old.get('published') and old.get('publishedAt') and not old_start:
  published=parse_start(old['publishedAt'])
 elif old.get('published') and not old_start and old.get('createdAt'):
  published=parse_start(old['createdAt'])
 else:published=now
 item['publishedAt']=published.isoformat()
 if kind=='stories':
  if old.get('published') and old.get('expiresAt') and old_start==start and old.get('publishedAt')==item['publishedAt']:
   item['expiresAt']=old['expiresAt']
  else:item['expiresAt']=(published+timedelta(days=7)).isoformat()

def post_live(item, now=None):
 if not item.get('published') or not item.get('active',True):return False
 try:
  start=parse_start(item.get('displayStartAt'))
  return start is None or start <= (now or datetime.now(timezone.utc))
 except (ValueError,TypeError,OverflowError):return False

def story_live(item, now=None):
 if not post_live(item,now):return False
 try:
  start=parse_start(item.get('publishedAt'));end=parse_start(item.get('expiresAt'))
  return bool(start and end and start <= (now or datetime.now(timezone.utc)) < end)
 except (ValueError,TypeError,OverflowError):return False
