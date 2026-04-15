from pydantic import BaseModel , ConfigDict , Field
from typing import Optional
from datetime import datetime

from schemas.management import ManagementResponse
# from schemas.document import DocumentResponse

class AdvanceBase(BaseModel):
    managementId: int
    remark: Optional[str] = Field(default=None, max_length=1000)
    docUrl: Optional[int] = Field(default=None)
    analyseProgress: Optional[float] = Field(default=0.0)
    conceptionProgress: Optional[float] = Field(default=0.0)
    implementationProgress: Optional[float] = Field(default=0.0)
    maintenanceProgress: Optional[float] = Field(default=0.0)

    model_config = ConfigDict(from_attributes=True)

class AdvanceCreate(AdvanceBase):
    pass

class AdvanceUpdate(BaseModel):
    remark: Optional[str] = Field(default=None, max_length=1000)
    docUrl: Optional[int] = Field(default=None)
    analyseProgress: Optional[float] = Field(default=None)
    conceptionProgress: Optional[float] = Field(default=None)
    implementationProgress: Optional[float] = Field(default=None)
    maintenanceProgress: Optional[float] = Field(default=None)

    model_config = ConfigDict(from_attributes=True)

class AdvanceResponse(AdvanceBase):
    id: int
    createdAt: datetime
    updatedAt: datetime

    model_config = ConfigDict(from_attributes=True)

class AdvanceFullJoin(AdvanceResponse):
    management: Optional[ManagementResponse] = None
    # doc: Optional[DocumentResponse] = None

    #TODO: add docs to shema and to get service 