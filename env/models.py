
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Literal


# ==================================================
# OBSERVATION MODEL
# ==================================================

class Observation(BaseModel):

    ticket_id: int

    customer_query: str

    history: List[str] = Field(default_factory=list)

    # Additional ticket information
    category: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None


# ==================================================
# ACTION MODEL
# ==================================================

class Action(BaseModel):

    # Supported actions
    action_type: Literal["classify", "respond", "escalate"]

    content: Optional[str] = None

    # Structured action information
    category: Optional[str] = None
    priority: Optional[str] = None
    escalation_reason: Optional[str] = None
    resolution_summary: Optional[str] = None


# ==================================================
# REWARD MODEL
# ==================================================

class Reward(BaseModel):

    # Overall reward score
    score: float

    # Explanation of the reward
    feedback: str

    # Supports strings, floats, integers and booleans
    breakdown: Dict[str, Any] = Field(default_factory=dict)
