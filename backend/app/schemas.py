from pydantic import BaseModel, EmailStr, Field

class MerchantCreate(BaseModel):
    legal_name: str = Field(min_length=2, max_length=200)
    display_name: str = Field(min_length=2, max_length=120)
    email: EmailStr

class PaymentIntentCreate(BaseModel):
    amount_minor: int = Field(gt=0, le=100_000_000_00)
    currency: str = Field(default="NGN", pattern="^NGN$")
    customer_email: EmailStr
