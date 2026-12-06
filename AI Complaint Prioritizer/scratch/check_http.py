import urllib.request
import json

urls = [
    'http://127.0.0.1:5000/',
    'http://127.0.0.1:5000/community',
    'http://127.0.0.1:5000/departments',
    'http://127.0.0.1:5000/department/login',
    'http://127.0.0.1:5000/department/dashboard',
    'http://127.0.0.1:5000/department/complaint/AICP-2026-00101',
    'http://127.0.0.1:5000/report',
    'http://127.0.0.1:5000/track',
    'http://127.0.0.1:5000/track/AICP-2026-00101',
    'http://127.0.0.1:5000/about'
]

for url in urls:
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            html = response.read().decode('utf-8')
            print(f"[SUCCESS] {url} -> Status {response.status} ({len(html)} bytes)")
    except urllib.error.HTTPError as e:
        print(f"[HTTP ERROR] {url} -> {e.code}: {e.reason}")
        print(e.read().decode('utf-8')[:500])
    except Exception as e:
        print(f"[ERROR] {url} -> {e}")
