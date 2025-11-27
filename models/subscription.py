from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from bson import ObjectId

class Subscription(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None)
    user_id: str
    plan_type: str = "medium"
    status: str = "active"
    page_limit: int = 5000
    credits_total: int = 25000
    credits_remaining: int = 25000
    billing_cycle: str = "monthly"
    amount: float = 60.00
    currency: str = "USD"
    current_period_start: datetime
    current_period_end: datetime
    cancel_at_period_end: bool = False
    cancelled_at: Optional[datetime] = None
    stripe_customer_id: Optional[str] = None
    stripe_subscription_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}
