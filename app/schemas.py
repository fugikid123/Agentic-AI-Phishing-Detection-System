from pydantic import BaseModel, Field

class Ingest(BaseModel):
  sender_name: str = ""
  sender_email: str
  subject: str
  body: str
  channel: str = Field("email", description="email|sms|chat")

class Feedback(BaseModel):
  message_id: str
  correct_label: int  # 1=phish, 0=safe
