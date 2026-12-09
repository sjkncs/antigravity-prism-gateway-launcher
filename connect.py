"""Configure an OpenAI-compatible Antigravity gateway using its live model catalog."""
import argparse
import getpass
import json
import os
from pathlib import Path
import secrets
import sys
import tempfile
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def origin(value):
    parts = urlsplit(value.strip())
    local = parts.hostname in ('localhost', '127.0.0.1', '::1')
    if (not parts.hostname or parts.username or parts.password or parts.query or parts.fragment
            or parts.path.rstrip('/') not in ('', '/v1')
            or not (parts.scheme == 'https' or local and parts.scheme == 'http')):
        raise ValueError('Enter an HTTPS gateway origin or its /v1 URL. HTTP is supported on loopback.')
    return f'{parts.scheme}://{parts.netloc}'


def request(opener, base, key, path, payload=None):
    body = None if payload is None else json.dumps(payload).encode()
    req = Request(base + path, data=body, headers={
        'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'})
    with opener.open(req, timeout=90) as result:
        return json.load(result)


def catalog(opener, base, key):
    ids = {}
    cursors = set()
    path = '/v1/models'
    while True:
        page = request(opener, base, key, path)
        for model in page['data']:
            name = model.get('id')
            if isinstance(name, str) and name.strip():
                ids[name] = None
        if not page.get('has_more'):
            break
        cursor = page.get('last_id') or (page['data'][-1]['id'] if page['data'] else None)
        if not cursor or cursor in cursors:
            raise ValueError('Model catalog pagination did not advance.')
        cursors.add(cursor)
        path = '/v1/models?' + urlencode({'after': cursor})
    if not ids:
        raise ValueError('The gateway returned an empty catalog.')
    return list(ids)


def setup(args):
    base = origin(args.gateway or input('Gateway URL: '))
    print('Using gateway', base, flush=True)
    key = os.environ.get('ANTIGRAVITY_GATEWAY_KEY') or getpass.getpass('API key (hidden): ')
    if not key:
        raise ValueError('Enter your gateway API key.')
    handlers = [NoRedirect()]
    if urlsplit(base).hostname in ('localhost', '127.0.0.1', '::1'):
        handlers.append(ProxyHandler({}))
    opener = build_opener(*handlers)
    ids = catalog(opener, base, key)
    print('Catalog:', len(ids), 'models')
    print('\n'.join(ids))
    config = args.config
    raw = config.read_bytes() if config.exists() else None
    data = json.loads(raw.decode('utf-8-sig')) if raw is not None else {}
    models = data.setdefault('models', {})
    default = args.model or models.get('defaultModelId')
    if args.model and default not in ids:
        raise ValueError('Selected model is missing from the catalog.')
    if default not in ids:
        default = next((name for name in ids if name.startswith(('gpt-', 'claude-', 'gemini-'))), ids[0])
    usable = []
    for model in (ids if args.test_all else [default]):
        try:
            result = request(opener, base, key, '/v1/chat/completions', {
                'model':model, 'messages':[{'role':'user','content':'Reply only OK.'}], 'stream':False})
            if not result['choices'][0]['message']['content']:
                raise ValueError('Empty chat reply')
            usable.append(model)
            print('Chat OK:', model, flush=True)
        except (HTTPError, URLError, ValueError, KeyError, IndexError, TypeError, TimeoutError) as exc:
            print('Chat failed:', model, getattr(exc, 'code', type(exc).__name__), flush=True)
    if not usable:
        raise ValueError('No successful chat reply. Check endpoint, model permissions and balance.')
    selected = usable if args.test_all else ids
    entries = {m['modelId']: m for m in models.get('list', []) if 'modelId' in m}
    models.update(defaultModelId=default if default in usable else usable[0],
                  list=[entries.get(name, {'modelId':name}) for name in selected])
    data.setdefault('gateway', {}).update(enabled=True, url=base, apiKey=key, wireProtocol='openai')
    if args.check_only:
        print('Checked without writing configuration.')
        return
    config.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=config.parent, delete=False, mode='w', encoding='utf8') as out:
        tmp = Path(out.name)
        json.dump(data, out, ensure_ascii=False, indent=2)
    try:
        if (config.read_bytes() if config.exists() else None) != raw:
            raise ValueError('Configuration changed during discovery. Run setup again.')
        if raw is not None:
            backup = config.with_name(config.name + '.' + secrets.token_hex(5) + '.bak')
            with os.fdopen(os.open(backup, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_BINARY', 0), 0o600), 'wb') as out:
                out.write(raw)
            print('Previous configuration:', backup)
        os.replace(tmp, config)
    finally:
        tmp.unlink(missing_ok=True)
    print('Configured', len(selected), 'menu entries. Restart Antigravity to reload.')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--gateway')
    p.add_argument('--model', help='Preferred chat model ID')
    p.add_argument('--test-all', action='store_true', help='Send one billable probe per ID and include successful chat models only')
    p.add_argument('--check-only', action='store_true')
    p.add_argument('--config', type=Path, default=Path.home()/'.gemini/config/config.json')
    try:
        setup(p.parse_args())
    except HTTPError as exc:
        sys.exit(f'Gateway HTTP {exc.code}. Check the gateway URL, key and permissions.')
    except (OSError, ValueError, KeyError, TypeError) as exc:
        sys.exit(str(exc))
