from pydantic import BaseModel , ConfigDict
from typing import Optional , List
from models.JoinReq import JoinReqType , JoinReqStatus
from datetime import datetime
from schemas.user import StudentPublic


class sendReq(BaseModel):

    groupId: int
    studentId: int
    reqType: JoinReqType  

    message: Optional[str | None] = None

    model_config = ConfigDict(populate_by_name=True)




class acceptReq(sendReq):
    reqId: int

    

class JoinReqResponse(BaseModel):
    id: int
    groupId: int
    studentId: int
    reqType: JoinReqType
    status: JoinReqStatus
    message: Optional[str | None] = None
    createdAt: datetime
    updatedAt: datetime

    model_config = ConfigDict(from_attributes=True)


class JoinReqStudentResponse(JoinReqResponse):
    student: StudentPublic
    