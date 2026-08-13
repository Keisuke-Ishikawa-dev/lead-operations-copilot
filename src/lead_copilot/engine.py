from __future__ import annotations
import re
from datetime import UTC,datetime,timedelta
from typing import Any

INTENTS={"demo":["demo","демо","показ"],"pricing":["price","cost","цена","стоим"],"integration":["crm","api","интеграц","битрикс","amo"],"support":["error","broken","ошиб","не работает"]}
URGENT=["urgent","today","срочно","сегодня","горит","останов"]
COMPANY=["company","team","employees","компания","сотрудник","отдел"]

def normalize_phone(value:str)->str:return re.sub(r"\D","",value)[-10:]
def identity_key(data:dict)->str:
    if normalize_phone(data.get("phone","")):return "phone:"+normalize_phone(data["phone"])
    if data.get("email"):return "email:"+data["email"].strip().lower()
    return f"channel:{data['channel']}:{data['external_id']}"

def qualify(data:dict)->dict[str,Any]:
    text=data["message"].lower();intent="other"
    for name,words in INTENTS.items():
        if any(word in text for word in words):intent=name;break
    score=25;reasons=[]
    if intent in {"demo","pricing","integration"}:score+=25;reasons.append("commercial intent")
    if any(word in text for word in URGENT):score+=25;reasons.append("time-sensitive request")
    if any(word in text for word in COMPANY):score+=15;reasons.append("business context")
    if data.get("phone") or data.get("email"):score+=10;reasons.append("contact available")
    score=min(score,100);priority="hot" if score>=75 else "warm" if score>=50 else "cold"
    owner="Support" if intent=="support" else "Solutions" if intent=="integration" else "Sales"
    sla=15 if priority=="hot" else 120 if priority=="warm" else 1440
    next_action={"support":"diagnose incident","integration":"schedule discovery call","demo":"schedule product demo","pricing":"clarify scope and send estimate"}.get(intent,"clarify the request")
    return {"intent":intent,"score":score,"priority":priority,"reasons":reasons,"suggested_owner":owner,"next_action":next_action,"sla_minutes":sla,"sla_due_at":(datetime.now(UTC)+timedelta(minutes=sla)).isoformat()}

def requires_approval(lead:dict)->bool:
    return lead["priority"]=="hot" or lead["classification"] in {"support","integration"}
