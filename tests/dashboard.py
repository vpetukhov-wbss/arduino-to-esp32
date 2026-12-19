"""Integration test. Run with Python 3.10+ and .NET 10 SDK."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import subprocess as sp
import tempfile, os, threading, time, urllib.request, json

responses = [(200, '{"ok":true,"seq":1,"tempC":22.75,"ageMs":50}'),
             (503, '{"ok":false}'),
             (200, '{"ok":true,"seq":3,"tempC":20.5,"ageMs":7000}'),
             (200, '{"ok":true,"seq":4,"tempC":-127,"ageMs":0}'),
             (200, '{"ok":true,"seq":5,"tempC":24.0,"ageMs":100}')]
class Fixture(BaseHTTPRequestHandler):
    def do_GET(self):
        status, body = responses.pop(0) if responses else (503, '{}')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(body.encode())

def get(path):
    client = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    return client.open('http://127.0.0.1:5180'+path, timeout=3).read()

root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as out:
    sp.run(['dotnet','publish', str(root/'host/Dashboard'),'-o',out],check=True)
    with ThreadingHTTPServer(('127.0.0.1',0),Fixture) as srv:
        threading.Thread(target=srv.serve_forever,daemon=True).start()
        env=dict(os.environ, STATION_URL=f'http://127.0.0.1:{srv.server_port}/reading',
                 NO_PROXY='localhost,127.0.0.1', no_proxy='localhost,127.0.0.1')
        p=sp.Popen(['dotnet','Dashboard.dll'],cwd=out,env=env,stdout=sp.DEVNULL)
        try:
            for i in range(40):
                time.sleep(1)
                if p.poll() is not None: raise RuntimeError('Dashboard stopped')
                try: data=json.loads(get('/api/history'))
                except OSError: continue
                if len(data['points'])>=5:break
            assert not data['demo']
            assert [x['tempC'] for x in data['points'][:5]]==[22.75,None,None,None,24.0]
            assert b'24.00' in get('/history.csv')
            assert b'canvas' in get('/')
            print('Dashboard integration OK')
        finally:
            p.terminate()
            p.wait(timeout=12)
            srv.shutdown()
