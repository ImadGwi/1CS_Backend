from pydantic import BaseModel , ConfigDict , Field
from models.Users import UserRole


class ChangeStateUser(BaseModel):
    newState: bool = Field(..., description="The state of the user")

class GetUsersBy(BaseModel):
    role: UserRole | None = Field(default=None, alias="role")
    isActive: bool | None = Field(default=None, alias="isActive")