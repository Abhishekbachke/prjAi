from pydantic import BaseModel


class EnquiryRequest(BaseModel):
    message: str


class AIResponse(BaseModel):
    reply: str
    intent: str
