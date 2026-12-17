
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Literal


class Observation(BaseModel):
    ticket_id: int
    customer_query: str
    history: List[str] = Field(default_factory=list)

    # Additional ticket information
    category: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None


class Action(BaseModel):
    # Actions supported by the environment
    action_type: Literal["classify", "respond", "escalate"]

    content: Optional[str] = None

    # Structured action information
    category: Optional[str] = None
    priority: Optional[str] = None
    escalation_reason: Optional[str] = None
    resolution_summary: Optional[str] = None


class Reward(BaseModel):
    score: float
    feedback: str

    # Individual reward components
    breakdown: Dict[str, float] = Field(default_factory=dict)
