from typing import Any, List, Optional
from pydantic import BaseModel, Field

class Source(BaseModel):
    document: str
    location: str
    quote: Optional[str] = None

class AgentResult(BaseModel):
    agent: str
    result: Any
    sources: List[Source] = Field(default_factory=list)
    confidence: float = Field(ge=0, le=1)
    needs_human_review: bool = False
    notes: Optional[str] = None
    model_used: str = "gemini-3.5-flash-lite"
