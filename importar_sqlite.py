"""Importa apenas acessos, grupos e usuarios da versao SQLite anterior. Executar uma vez."""
import os, sqlite3, json, sys
from psycopg.types.json import Jsonb
import psycopg
from pathlib import Path
if len(sys.argv)!=2: raise SystemExit('Uso: py importar_sqlite.py C:\\caminho\\intraweb.db')
path=Path(sys.argv[1])
if not path.is_file():raise SystemExit('Arquivo SQLite nao encontrado.')
dsn=os.environ.get('DATABASE_URL')
if not dsn:raise SystemExit('Defina DATABASE_URL.')
with sqlite3.connect(f'file:{path.as_posix()}?mode=ro',uri=True) as source:
 rows=source.execute("select kind,id,data from records where kind in ('access','groups','users')").fetchall()
 records=[(k,i,json.loads(d)) for k,i,d in rows]
 if not any(k=='users' for k,_,_ in records):raise SystemExit('Banco de origem nao possui usuarios; importacao cancelada.')
with psycopg.connect(dsn) as target:
 target.execute('create table if not exists records (kind text not null, id text not null, data jsonb not null, primary key(kind,id))')
 target.execute("create unique index if not exists intraweb_user_login_unique on records (lower(data->>'login')) where kind='users'")
 if target.execute("select 1 from records where kind='users' limit 1").fetchone():raise SystemExit('Banco PostgreSQL ja possui usuarios. Importacao cancelada; nao sobrescrevemos cadastros existentes.')
 for kind,ident,data in records:
  target.execute('insert into records(kind,id,data) values(%s,%s,%s) on conflict(kind,id) do update set data=excluded.data',(kind,ident,Jsonb(data)))
print(f'Importacao concluida: {len(records)} registros. Mensagens e anexos do comunicador nao sao importados.')
