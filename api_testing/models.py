from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StrictBool, StrictInt, StrictStr


class ApiMessage(BaseModel):
    code: StrictInt
    type: StrictStr
    message: StrictStr


class UserModel(BaseModel):
    model_config = ConfigDict(extra='ignore')

    id: StrictInt = Field(ge=1)
    username: StrictStr = Field(min_length=1)
    firstName: StrictStr = Field(min_length=1)
    lastName: StrictStr = Field(min_length=1)
    email: EmailStr
    password: StrictStr = Field(min_length=3)
    phone: StrictStr = Field(min_length=3)
    userStatus: StrictInt


class OrderModel(BaseModel):
    model_config = ConfigDict(extra='ignore')

    id: StrictInt = Field(ge=1)
    petId: StrictInt = Field(ge=1)
    quantity: StrictInt = Field(ge=1)
    shipDate: datetime
    status: Literal['placed', 'approved', 'delivered']
    complete: StrictBool
