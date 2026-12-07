import re
from typing import Any, List, Literal, Optional
from pydantic import BaseModel, Field, field_validator, model_validator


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

    @model_validator(mode="after")
    def enforce_guardrails(self) -> "AgentResult":
        # Automatically require human review if confidence is low or citations are missing
        if self.confidence < 0.85 or len(self.sources) == 0:
            self.needs_human_review = True
        return self


class NormalizedPrice(BaseModel):
    raw_text: str
    amount: float
    currency: Literal["USD", "INR", "UNKNOWN"] = "UNKNOWN"

    @model_validator(mode="before")
    @classmethod
    def parse_currency_and_amount(cls, data: Any) -> Any:
        # Accepts either a raw string like "₹18,65,230.50" or a dict from LLM JSON
        if isinstance(data, str):
            raw = data.strip()
        elif isinstance(data, dict):
            raw = str(data.get("raw_text") or data.get("amount") or "").strip()
        else:
            return data

        # 1. Detect currency BEFORE stripping symbols so context is never lost
        currency = "UNKNOWN"
        if "₹" in raw or "INR" in raw.upper() or "RS" in raw.upper():
            currency = "INR"
        elif "$" in raw or "USD" in raw.upper():
            currency = "USD"

        # 2. Strip currency symbols, commas (both US 1,000 and Indian 1,00,000), and whitespace
        cleaned = re.sub(r"[^\d.\-]", "", raw)
        if not cleaned:
            raise ValueError(f"Could not parse numeric amount from: '{raw}'")

        return {
            "raw_text": raw,
            "amount": float(cleaned),
            "currency": data.get("currency", currency) if isinstance(data, dict) else currency,
        }

    @field_validator("amount")
    @classmethod
    def check_non_negative(cls, v: float) -> float:
        if v < 0:
            raise ValueError("Bid amount cannot be negative")
        return round(v, 2)
