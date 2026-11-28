from pydantic import BaseModel, Field

class NotificationRequest(BaseModel):
    recipient: str = Field(min_length=3, max_length=320)
    channel: str = Field(pattern="^(email|sms|push)$")
    subject: str = Field(default="", max_length=200)
    message: str = Field(min_length=1, max_length=10000)
