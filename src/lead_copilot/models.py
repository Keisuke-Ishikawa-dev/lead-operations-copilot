from __future__ import annotations
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class LeadIn(BaseModel):
    model_config=ConfigDict(extra="forbid")
    channel:Literal["website","telegram","phone","email"]
    external_id:str=Field(min_length=1,max_length=100)
    name:str=Field(min_length=1,max_length=150)
    phone:str=""
    email:str=""
    message:str=Field(min_length=2,max_length=5000)
    consent:bool=False

class ApprovalIn(BaseModel):
    model_config=ConfigDict(extra="forbid")
    decision:Literal["approve","reject"]
    reviewer:str=Field(min_length=2,max_length=100)
    note:str=""

class LeadPatch(BaseModel):
    model_config=ConfigDict(extra="forbid")
    owner:str|None=None
    stage:Literal["new","qualified","contacted","won","lost"]|None=None
    note:str|None=None
