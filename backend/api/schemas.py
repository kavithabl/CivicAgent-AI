from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=6000)
    history: list[dict[str, str]] = Field(default_factory=list)

class ChatResponse(BaseModel):
    agent: str
    answer: str
    sources: list[str] = []

class FeedbackRequest(BaseModel):
    message: str = Field(min_length=1, max_length=3000)
    rating: int = Field(ge=1, le=5)
