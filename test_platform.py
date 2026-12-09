import json
import os
import platform
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


class Gateway(BaseHTTPRequestHandler):
    def reply(self, data, status=200):
        self.send_response(status)
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def do_GET(self):
        assert self.path == '/v1/models'
        assert self.headers['Authorization'] == 'Bearer fixture'
        self.reply({'data': [{'id': 'chat-demo'}, {'id': 'embed-demo'}]})

    def do_POST(self):
        assert self.path == '/v1/chat/completions'
        model = json.loads(self.rfile.read(int(self.headers['Content-Length'])))['model']
        if model == 'chat-demo':
            self.reply({'choices': [{'message': {'content': 'OK'}}]})
        else:
            self.reply({'error': 'unsupported'}, 400)


if __name__ == '__main__':
    print(platform.platform(), platform.machine(), flush=True)
    with tempfile.TemporaryDirectory() as directory, HTTPServer(('127.0.0.1', 0), Gateway) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        env = dict(os.environ, HOME=directory, USERPROFILE=directory, ANTIGRAVITY_GATEWAY_KEY='fixture')
        cmd = [sys.executable, 'connect.py', '--gateway', f'http://127.0.0.1:{server.server_port}', '--test-all']
        config = Path(directory)/'.gemini/config/config.json'
        subprocess.run(cmd, env=env, check=True)
        data = json.loads(config.read_bytes())
        assert data['models'] == {'defaultModelId': 'chat-demo', 'list': [{'modelId': 'chat-demo'}]}
        data['plugins'] = {'example': {'enabled': True}}
        config.write_text(json.dumps(data), encoding='utf8')
        original = config.read_bytes()
        subprocess.run(cmd, env=env, check=True)
        backup, = config.parent.glob('*.bak')
        assert backup.read_bytes() == original and json.loads(config.read_bytes()) == data
        if os.name == 'posix':
            assert all(path.stat().st_mode & 0o077 == 0 for path in (config, backup))
        server.shutdown()
