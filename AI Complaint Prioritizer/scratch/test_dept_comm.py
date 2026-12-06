import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app import create_app
from flask import render_template
import urllib.request

app = create_app()

with app.test_client() as client:
    # 1. Test /community
    resp_comm = client.get('/community')
    print(f"/community status: {resp_comm.status_code}")
    if resp_comm.status_code != 200:
        print(resp_comm.data.decode('utf-8'))

    # 2. Test /department/dashboard
    resp_dept = client.get('/department/dashboard')
    print(f"/department/dashboard status: {resp_dept.status_code}")
    if resp_dept.status_code != 200:
        print(resp_dept.data.decode('utf-8'))

    # 3. Test /department/dashboard with filters
    for p in ['Critical', 'High', 'Medium', 'Low']:
        resp = client.get(f'/department/dashboard?priority={p}')
        print(f"/department/dashboard?priority={p} status: {resp.status_code}")

    for s in ['Department Assigned', 'Accepted', 'In Progress', 'Resolved', 'Escalated']:
        resp = client.get(f'/department/dashboard?status={s}')
        print(f"/department/dashboard?status={s} status: {resp.status_code}")

    # 4. Test /department/complaint/<id>
    resp_detail = client.get('/department/complaint/AICP-2026-00101')
    print(f"/department/complaint/AICP-2026-00101 status: {resp_detail.status_code}")
    if resp_detail.status_code != 200:
        print(resp_detail.data.decode('utf-8'))
