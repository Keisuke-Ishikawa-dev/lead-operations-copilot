import asyncio,httpx
from lead_copilot.web import create_app

def test_complete_api_flow(tmp_path):
    async def flow():
        app=create_app(str(tmp_path/'test.db'),auto_seed=False)
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://test') as http:
            data={'channel':'telegram','external_id':'tg-1','name':'Ivan','phone':'79990001122','message':'Срочно не работает CRM компании','consent':True}
            created=await http.post('/api/leads',json=data);assert created.status_code==202;lead=created.json()['lead']
            blocked=await http.post(f"/api/leads/{lead['id']}/crm-sync");assert blocked.status_code==409
            approved=await http.post(f"/api/leads/{lead['id']}/approval",json={'decision':'approve','reviewer':'Ops','note':'verified'});assert approved.status_code==200
            sync=await http.post(f"/api/leads/{lead['id']}/crm-sync");assert sync.status_code==200 and sync.json()['created']
            detail=(await http.get(f"/api/leads/{lead['id']}")).json();assert detail['crm_id'] and len(detail['audit'])==3
    asyncio.run(flow())
