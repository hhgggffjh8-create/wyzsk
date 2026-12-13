import concurrent.futures
import http.client
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

root=Path(__file__).resolve().parents[1]
blob=(root/'examples/sample.kspkg').read_bytes()
token='integration-test-user-one'
other='integration-test-user-two'
with tempfile.TemporaryDirectory() as tmp:
    import socket
    with socket.socket() as s:
        s.bind(('127.0.0.1',0))
        port=s.getsockname()[1]
    env=dict(os.environ,KS_DATABASE=tmp+'/store.sqlite', KS_PORT=str(port),KS_USERS=json.dumps({'a':token,'b':other}))
    def start():
        proc=subprocess.Popen([sys.executable,os.getenv('KS_TEST_SERVER',str(root/'server/server.py' if (root/'server/server.py').exists() else root/'server.py'))],env=env)
        for _ in range(100):
            try:
                with socket.create_connection(('127.0.0.1',port),timeout=.2): return proc
            except OSError: time.sleep(.05)
        raise RuntimeError('server startup failed')
    def req(method,path,body=None,revision=0,auth=token,headers=None):
        conn=http.client.HTTPConnection('127.0.0.1',port)
        conn.request(method,path,body,{'Authorization':'Bearer '+auth,'If-Match':f'"{revision}"',**(headers or {})})
        result=conn.getresponse()
        data=result.read()
        conn.close()
        return result.status,data
    proc=start()
    try:
        path='/v1/packages/example'
        assert req('GET',path,auth='incorrect')[0]==401
        assert req('PUT',path,b'broken')[0]==422
        assert req('PUT',path,blob)[0]==201
        assert req('GET',path)==(200,blob)
        assert req('GET',path,auth=other)[0]==404
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            assert sorted(pool.map(lambda _:req('PUT',path,blob,1)[0],range(2)))==[201,409]
        assert req('GET',path+'?revision=1')==(200,blob)
        proc.terminate();proc.wait();proc=start()
        assert json.loads(req('GET','/v1/packages')[1])==[{'id':'example','revision':2}]
        status,session=req('POST',path+'/uploads',revision=2,headers={'Upload-Length':str(len(blob))})
        assert status==201
        handle='/v1/uploads/'+json.loads(session)['upload']
        assert req('PATCH',handle,blob[:256],headers={'Upload-Offset':'0'})[0]==200
        proc.terminate();proc.wait();proc=start()
        assert json.loads(req('GET',handle)[1])['offset']==256
        assert req('PATCH',handle,blob[256:],headers={'Upload-Offset':'0'})[0]==409
        assert req('PATCH',handle,blob[256:],headers={'Upload-Offset':'256'})[0]==201
        assert req('GET',path+'?revision=3')==(200,blob)
        changes=json.loads(req('GET','/v1/changes?after=0')[1])
        assert [row['revision'] for row in changes['changes']]==[1,2,3]
        assert not json.loads(req('GET','/v1/changes?after='+str(changes['after']))[1])['changes']
        assert not json.loads(req('GET','/v1/changes?after=0',auth=other)[1])['changes']
        print('PASS incremental revision cursor and ownership filter')
        print('PASS resumable chunks, restart between chunks, stale offset rejection')
        print('PASS authentication, corrupt input, upload, exact download, namespace isolation, concurrent conflict, historical revision, restart persistence')
    finally:
        proc.terminate();proc.wait()
