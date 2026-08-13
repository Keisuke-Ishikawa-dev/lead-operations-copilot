from __future__ import annotations
import json,sqlite3
from datetime import UTC,datetime
from pathlib import Path
from threading import RLock
from uuid import uuid4
from .engine import identity_key,qualify

class Store:
    def __init__(self,path="data/leads.db"):
        if path!=":memory:":Path(path).parent.mkdir(parents=True,exist_ok=True)
        self.db=sqlite3.connect(path,check_same_thread=False);self.db.row_factory=sqlite3.Row;self.lock=RLock()
        self.db.executescript("""
        PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS leads(id TEXT PRIMARY KEY,identity_key TEXT UNIQUE,name TEXT,phone TEXT,email TEXT,classification TEXT,score INTEGER,priority TEXT,owner TEXT,stage TEXT,next_action TEXT,sla_due_at TEXT,approval_status TEXT,crm_id TEXT,created_at TEXT,updated_at TEXT);
        CREATE TABLE IF NOT EXISTS messages(id TEXT PRIMARY KEY,lead_id TEXT,channel TEXT,external_id TEXT UNIQUE,message TEXT,consent INTEGER,created_at TEXT);
        CREATE TABLE IF NOT EXISTS approvals(id TEXT PRIMARY KEY,lead_id TEXT,decision TEXT,reviewer TEXT,note TEXT,created_at TEXT);
        CREATE TABLE IF NOT EXISTS audit(id TEXT PRIMARY KEY,event TEXT,lead_id TEXT,details TEXT,created_at TEXT);
        CREATE TABLE IF NOT EXISTS crm_records(id TEXT PRIMARY KEY,lead_id TEXT UNIQUE,payload TEXT,created_at TEXT);
        """)
    def now(self):return datetime.now(UTC).isoformat()
    def audit(self,event,lead_id,details):self.db.execute("INSERT INTO audit VALUES(?,?,?,?,?)",(str(uuid4()),event,lead_id,json.dumps(details,ensure_ascii=False),self.now()))
    def ingest(self,data):
        duplicate_message=self.db.execute("SELECT lead_id FROM messages WHERE external_id=?",(data["external_id"],)).fetchone()
        if duplicate_message:return self.get(duplicate_message["lead_id"]),False,"event_id"
        key=identity_key(data);existing=self.db.execute("SELECT id FROM leads WHERE identity_key=?",(key,)).fetchone();analysis=qualify(data);now=self.now()
        with self.lock:
            if existing:
                lead_id=existing["id"];self.db.execute("UPDATE leads SET score=max(score,?),priority=?,classification=?,next_action=?,sla_due_at=?,updated_at=? WHERE id=?",(analysis["score"],analysis["priority"],analysis["intent"],analysis["next_action"],analysis["sla_due_at"],now,lead_id));merged=True
            else:
                lead_id=str(uuid4());self.db.execute("INSERT INTO leads VALUES(?,?,?,?,?,?,?,?,?,'new',?,?, 'pending',NULL,?,?)",(lead_id,key,data["name"],data.get("phone",""),data.get("email",""),analysis["intent"],analysis["score"],analysis["priority"],analysis["suggested_owner"],analysis["next_action"],analysis["sla_due_at"],now,now));merged=False
            self.db.execute("INSERT INTO messages VALUES(?,?,?,?,?,?,?)",(str(uuid4()),lead_id,data["channel"],data["external_id"],data["message"],int(data.get("consent",False)),now));self.audit("lead.merged" if merged else "lead.created",lead_id,{"channel":data["channel"],"analysis":analysis});self.db.commit()
        return self.get(lead_id),True,"merged" if merged else "created"
    def get(self,lead_id):
        row=self.db.execute("SELECT * FROM leads WHERE id=?",(lead_id,)).fetchone()
        if not row:raise KeyError(lead_id)
        item=dict(row);item["messages"]=[dict(x) for x in self.db.execute("SELECT * FROM messages WHERE lead_id=? ORDER BY created_at",(lead_id,))];item["audit"]=[]
        for x in self.db.execute("SELECT * FROM audit WHERE lead_id=? ORDER BY created_at DESC",(lead_id,)):
            event=dict(x);event["details"]=json.loads(event["details"]);item["audit"].append(event)
        return item
    def list(self):return [self.get(x["id"]) for x in self.db.execute("SELECT id FROM leads ORDER BY score DESC,created_at DESC")]
    def approve(self,lead_id,decision,reviewer,note):
        self.get(lead_id);now=self.now();self.db.execute("INSERT INTO approvals VALUES(?,?,?,?,?,?)",(str(uuid4()),lead_id,decision,reviewer,note,now));self.db.execute("UPDATE leads SET approval_status=?,updated_at=? WHERE id=?",(decision,now,lead_id));self.audit("approval."+decision,lead_id,{"reviewer":reviewer,"note":note});self.db.commit();return self.get(lead_id)
    def sync_crm(self,lead_id):
        lead=self.get(lead_id)
        if lead["approval_status"]!="approve":raise PermissionError("Human approval required")
        existing=self.db.execute("SELECT id FROM crm_records WHERE lead_id=?",(lead_id,)).fetchone()
        if existing:return {"crm_id":existing["id"],"created":False}
        crm_id="crm_"+uuid4().hex[:10];payload={"name":lead["name"],"owner":lead["owner"],"stage":"qualified","priority":lead["priority"],"next_action":lead["next_action"]};self.db.execute("INSERT INTO crm_records VALUES(?,?,?,?)",(crm_id,lead_id,json.dumps(payload),self.now()));self.db.execute("UPDATE leads SET crm_id=?,stage='qualified',updated_at=? WHERE id=?",(crm_id,self.now(),lead_id));self.audit("crm.synced",lead_id,{"crm_id":crm_id});self.db.commit();return {"crm_id":crm_id,"created":True}
