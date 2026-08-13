from lead_copilot.engine import identity_key,normalize_phone,qualify

def test_phone_normalization_and_identity():
    assert normalize_phone('+7 (999) 123-45-67')=='9991234567'
    assert identity_key({'phone':'+7 999 123-45-67','email':'x@y.z','channel':'website','external_id':'1'})=='phone:9991234567'

def test_hot_integration_is_explainable():
    result=qualify({'message':'Срочно нужна интеграция CRM для компании, демо сегодня','phone':'79991234567','email':''})
    assert result['intent']=='demo' or result['intent']=='integration'
    assert result['priority']=='hot' and result['score']>=75
    assert 'time-sensitive request' in result['reasons']
