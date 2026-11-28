from typing import Literal
from pydantic import BaseModel, EmailStr, Field

class MerchantCreate(BaseModel):
    legal_name: str = Field(min_length=2, max_length=200)
    display_name: str = Field(min_length=2, max_length=120)
    email: EmailStr

class ConnectAccountRequest(BaseModel):
    split_type: Literal["percentage", "flat"]
    platform_share: int = Field(ge=0, le=100)
    own_risk: bool

class PaymentIntentCreate(BaseModel):
    amount_minor: int = Field(gt=0, le=100_000_000_00)
    currency: str = Field(default="NGN", pattern="^NGN$")
