"""Compromissos pessoais: acesso obrigatoriamente limitado ao dono autenticado."""
import re
import secrets
from datetime import datetime
from tasks import normalize_recurrence, normalize_time


def create_schema(c):
    c.execute('create table if not exists personal_events (user_id text not null, id text not null, data jsonb not null, primary key(user_id,id))')


def list_personal(c, user_id):
    return [row[0] for row in c.execute('select data from personal_events where user_id=%s order by id', (user_id,)).fetchall()]


def save_personal(c, user_id, item, jsonb):
    if not isinstance(item, dict):
        raise ValueError('Compromisso inválido')
    title = item.get('title')
    date = item.get('eventDate')
    body = item.get('body', '')
    ident = item.get('id')
    if not isinstance(title, str) or not title.strip() or len(title) > 200:
        raise ValueError('Título inválido')
    if not isinstance(date, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', date):
        raise ValueError('Data inválida')
    datetime.strptime(date, '%Y-%m-%d')
    if not isinstance(body, str) or len(body) > 3000:
        raise ValueError('Detalhes inválidos')
    if ident is not None and (not isinstance(ident, str) or not re.fullmatch(r'[a-f0-9]{32}', ident)):
        raise ValueError('Identificador inválido')
    previous = None
    if ident:
        row = c.execute('select data from personal_events where user_id=%s and id=%s for update', (user_id, ident)).fetchone()
        if not row:
            return None
        previous = row[0]
    recurrence = normalize_recurrence(item.get('recurrence', previous.get('recurrence') if previous else None))
    tm = normalize_time(item.get('time', previous.get('time', '') if previous else ''))
    record = {'id': ident or secrets.token_hex(16), 'title': title.strip(), 'eventDate': date, 'time': tm, 'body': body, 'recurrence': recurrence}
    if ident:
        result = c.execute('update personal_events set data=%s where user_id=%s and id=%s returning id', (jsonb(record), user_id, ident)).fetchone()
        if not result:
            return None
    else:
        c.execute('insert into personal_events(user_id,id,data) values(%s,%s,%s)', (user_id, record['id'], jsonb(record)))
    return record


def delete_personal(c, user_id, ident):
    if not isinstance(ident, str) or not re.fullmatch(r'[a-f0-9]{32}', ident):
        raise ValueError('Identificador inválido')
    return bool(c.execute('delete from personal_events where user_id=%s and id=%s returning id', (user_id, ident)).fetchone())
