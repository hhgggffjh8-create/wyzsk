"""Versioned private package storage. Run with python3 server.py."""
import hashlib
import hmac
import io
import json
import os
import re
import sqlite3
import zipfile
import uuid
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

limit = 128 * 1024 * 1024

def verify(blob):
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        entries = z.infolist()
        names = set(z.namelist())
        if (len(entries) != len(names) or len(entries) > 1600
            or sum(i.file_size for i in entries) > limit
            or any(not re.fullmatch(r'portable-manifest\.json|package\.json|resources/(index\.json|[\w-]+\.bin)', n) for n in names)):
            raise ValueError('invalid archive directory')
        manifest = json.loads(z.read('portable-manifest.json'))
        if manifest['format'] != 'knowledge-studio-package' or manifest['schema'] != 1:
            raise ValueError('unsupported format')
        remaining = names - {'portable-manifest.json'}
        if not {'package.json', 'resources/index.json'} <= remaining:
            raise ValueError('missing package data')
        for item in manifest['files']:
            name = item['path']
            remaining.remove(name)
            raw = z.read(name)
            if len(raw) != item['size'] or hashlib.sha256(raw).hexdigest() != item['sha256']:
                raise ValueError('integrity mismatch')
        if remaining:
            raise ValueError('unlisted entries')

class API(BaseHTTPRequestHandler):
    def reply(self, status, data, kind='application/json', revision=None):
        if kind == 'application/json':
            data = json.dumps(data).encode()
        self.send_response(status)
        self.send_header('Content-Type', kind)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        if revision: self.send_header('ETag', f'"{revision}"')
        self.end_headers()
        self.wfile.write(data)

    def dispatch(self, upload):
        token = self.headers.get('Authorization', '')
        user = next((u for u,t in self.server.users.items() if hmac.compare_digest(token.encode(), ('Bearer '+t).encode())), None)
        if user is None: return self.reply(401, {'error':'authentication required'})
        uri = urlsplit(self.path)
        with closing(sqlite3.connect(self.server.database, timeout=15)) as db:
            create = re.fullmatch(r'/v1/packages/([A-Za-z0-9_-]{1,100})/uploads', uri.path)
            session = re.fullmatch(r'/v1/uploads/([a-f0-9]{32})', uri.path)
            if create and self.command == 'POST':
                length = self.headers.get('Upload-Length','')
                base = self.headers.get('If-Match','')
                if not length.isdecimal() or not 0 < int(length) <= limit or not re.fullmatch(r'"[0-9]+"',base):
                    return self.reply(400,{'error':'invalid length or base revision'})
                handle = uuid.uuid4().hex
                with db:
                    db.execute('INSERT INTO uploads VALUES(?,?,?,?,?,0)',(user,handle,create[1],int(base[1:-1]),int(length)))
                return self.reply(201,{'upload':handle,'offset':0})
            if session:
                handle = session[1]
                with db:
                    db.execute('BEGIN IMMEDIATE')
                    row = db.execute('SELECT id,base,size,pos FROM uploads WHERE owner=? AND handle=?',(user,handle)).fetchone()
                    if not row: return self.reply(404,{'error':'unknown upload'})
                    key,base,size,pos=row
                    if self.command == 'GET': return self.reply(200,{'offset':pos,'size':size})
                    if self.command == 'DELETE':
                        db.execute('DELETE FROM chunks WHERE handle=?',(handle,))
                        db.execute('DELETE FROM uploads WHERE handle=?',(handle,))
                        return self.reply(200,{'deleted':True})
                    if self.command != 'PATCH': return self.reply(405,{'error':'unsupported method'})
                    if self.headers.get('Upload-Offset') != str(pos): return self.reply(409,{'offset':pos})
                    length = self.headers.get('Content-Length','')
                    if not length.isdecimal() or not 0 < int(length) <= min(4*1024*1024,size-pos):
                        return self.reply(413,{'error':'invalid chunk size'})
                    data = self.rfile.read(int(length))
                    if len(data)!=int(length): return self.reply(400,{'error':'incomplete chunk'})
                    if pos+len(data)==size:
                        blob=b''.join(r[0] for r in db.execute('SELECT data FROM chunks WHERE handle=? ORDER BY pos',(handle,)))+data
                        try: verify(blob)
                        except (ValueError, KeyError, TypeError, RuntimeError, zipfile.BadZipFile, OSError):
                            return self.reply(422,{'error':'invalid package'})
                        rev=db.execute('SELECT COALESCE(MAX(rev),0) FROM versions WHERE owner=? AND id=?',(user,key)).fetchone()[0]
                        if rev!=base: return self.reply(409,{'revision':rev})
                        db.execute('INSERT INTO versions VALUES(?,?,?,?)',(user,key,rev+1,blob))
                        db.execute('DELETE FROM chunks WHERE handle=?',(handle,))
                        db.execute('DELETE FROM uploads WHERE handle=?',(handle,))
                        db.commit()
                        return self.reply(201,{'revision':rev+1})
                    db.execute('INSERT INTO chunks VALUES(?,?,?)',(handle,pos,data))
                    db.execute('UPDATE uploads SET pos=? WHERE handle=?',(pos+len(data),handle))
                    db.commit()
                    return self.reply(200,{'offset':pos+len(data)})
            if self.command not in ('GET','PUT'): return self.reply(405,{'error':'unsupported method'})
            if uri.path == '/v1/changes' and not upload:
                cursor = parse_qs(uri.query).get('after',['0'])[0]
                if not cursor.isdecimal() or len(cursor)>18: return self.reply(400,{'error':'invalid cursor'})
                rows = db.execute('SELECT rowid,id,rev FROM versions WHERE owner=? AND rowid>? ORDER BY rowid LIMIT 256',(user,int(cursor))).fetchall()
                return self.reply(200,{'changes':[dict(cursor=c,id=k,revision=v) for c,k,v in rows],'after':rows[-1][0] if rows else int(cursor)})
            if uri.path == '/v1/packages' and not upload:
                rows = db.execute('SELECT id,MAX(rev) FROM versions WHERE owner=? GROUP BY id ORDER BY id',(user,))
                return self.reply(200, [dict(id=k, revision=v) for k,v in rows])
            match = re.fullmatch(r'/v1/packages/([A-Za-z0-9_-]{1,100})', uri.path)
            if not match: return self.reply(404, {'error':'unknown route'})
            key = match[1]
            if not upload:
                revision = parse_qs(uri.query).get('revision',[None])[0]
                row = db.execute('SELECT rev,data FROM versions WHERE owner=? AND id=? AND (? IS NULL OR rev=?) ORDER BY rev DESC LIMIT 1',(user,key,revision,revision)).fetchone()
                return self.reply(200,row[1],'application/zip',row[0]) if row else self.reply(404,{'error':'missing version'})
            size = self.headers.get('Content-Length','')
            if not size.isdecimal() or not 0 < int(size) <= limit: return self.reply(413,{'error':'invalid size'})
            blob = self.rfile.read(int(size))
            try: verify(blob)
            except (ValueError, KeyError, TypeError, RuntimeError, zipfile.BadZipFile, OSError):
                return self.reply(422,{'error':'invalid package'})
            with db:
                db.execute('BEGIN IMMEDIATE')
                revision = db.execute('SELECT COALESCE(MAX(rev),0) FROM versions WHERE owner=? AND id=?',(user,key)).fetchone()[0]
                if self.headers.get('If-Match') != f'"{revision}"': return self.reply(409,{'revision':revision})
                db.execute('INSERT INTO versions VALUES(?,?,?,?)',(user,key,revision+1,blob))
            self.reply(201,{'revision':revision+1},revision=revision+1)
    def do_GET(self):
        path = urlsplit(self.path).path
        assets = {'/':'index.html','/index.html':'index.html','/offline.js':'offline.js','/sw.js':'sw.js','/manifest.webmanifest':'manifest.webmanifest','/icon-192.png':'icon-192.png','/icon-512.png':'icon-512.png'}
        if path in assets and self.server.web:
            name = assets[path]
            return self.reply(200,(self.server.web/name).read_bytes(), 'text/html; charset=utf-8' if name.endswith('.html') else ('application/manifest+json' if name.endswith('.webmanifest') else 'image/png' if name.endswith('.png') else 'text/javascript'))
        self.dispatch(False)
    def do_POST(self): self.dispatch(True)
    def do_PATCH(self): self.dispatch(True)
    def do_DELETE(self): self.dispatch(True)
    def do_PUT(self): self.dispatch(True)

if __name__ == '__main__':
    users = json.loads(os.environ['KS_USERS'])
    if not users or any(not isinstance(t,str) or len(t)<20 for t in users.values()) or len(set(users.values()))!=len(users):
        raise SystemExit('KS_USERS requires distinct tokens of at least 20 characters')
    path = Path(os.getenv('KS_DATABASE','studio.sqlite'))
    with closing(sqlite3.connect(path)) as db:
        db.execute('CREATE TABLE IF NOT EXISTS uploads(owner TEXT,handle TEXT PRIMARY KEY,id TEXT,base INTEGER,size INTEGER,pos INTEGER)')
        db.execute('CREATE TABLE IF NOT EXISTS chunks(handle TEXT,pos INTEGER,data BLOB,PRIMARY KEY(handle,pos))')
        db.execute('PRAGMA journal_mode=WAL')
        db.execute('CREATE TABLE IF NOT EXISTS versions(owner TEXT,id TEXT,rev INTEGER,data BLOB,PRIMARY KEY(owner,id,rev))')
    httpd = ThreadingHTTPServer((os.getenv('KS_BIND','127.0.0.1'), int(os.getenv('KS_PORT','8787'))), API)
    httpd.users, httpd.database = users, path
    httpd.web = Path(os.environ['KS_WEB_ROOT']) if os.getenv('KS_WEB_ROOT') else None
    httpd.serve_forever()
