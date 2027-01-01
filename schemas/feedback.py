from pydantic import BaseModel

class FeedbackCreateRequest(BaseModel):
    evaluation_id: str
    comment: str
