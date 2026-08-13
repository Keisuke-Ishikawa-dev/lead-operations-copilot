import pytest
from lead_copilot.store import Store

def payload(event='evt-1',phone='+7 999 123-45-67',message='Нужна цена и демо для компании'):
    return {'channel':'website','external_id':event,'name':'Anna','phone':phone,'email':'','message':message,'consent':True}

def test_duplicate_event_is_idempotent():
    s=Store(':memory:');first=s.ingest(payload());second=s.ingest(payload())
    assert first[1:] == (True,'created')
    assert second[1:] == (False,'event_id')
    assert len(s.list())==1 and len(s.list()[0]['messages'])==1

def test_same_identity_merges_touchpoints():
    s=Store(':memory:');first=s.ingest(payload())[0];second=s.ingest(payload('evt-2',message='Срочно нужна интеграция CRM'))[0]
    assert first['id']==second['id'] and len(second['messages'])==2

def test_crm_requires_approval_and_sync_is_idempotent():
    s=Store(':memory:');lead=s.ingest(payload())[0]
    with pytest.raises(PermissionError):s.sync_crm(lead['id'])
    s.approve(lead['id'],'approve','Manager','checked')
    first=s.sync_crm(lead['id']);second=s.sync_crm(lead['id'])
    assert first['created'] is True and second=={'crm_id':first['crm_id'],'created':False}
    assert s.get(lead['id'])['stage']=='qualified'

def test_rejected_action_cannot_sync():
    s=Store(':memory:');lead=s.ingest(payload())[0];s.approve(lead['id'],'reject','Manager','invalid')
    with pytest.raises(PermissionError):s.sync_crm(lead['id'])
