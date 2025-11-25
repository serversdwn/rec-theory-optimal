"""
Pydantic schemas for API responses.
"""

from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class Action(BaseModel):
    """Represents a single available action at a node."""
    action: str = Field(..., description="Action type (fold/call/raise)")
    amount: int = Field(..., description="Bet/raise amount in chips")


class EVMap(BaseModel):
    """EV values for each action."""
    class Config:
        extra = "allow"  # Allow dynamic action names


class HandStrategy(BaseModel):
    """Strategy for a single hand (e.g., 'AKs')."""
    fold: Optional[float] = Field(0.0, description="Fold frequency")
    call: Optional[float] = Field(0.0, description="Call frequency")
    raise_: Optional[float] = Field(0.0, alias="raise", description="Raise frequency")
    allin: Optional[float] = Field(0.0, description="All-in frequency")
    best_action: str = Field(..., description="Action with highest EV")
    evs: Dict[str, float] = Field(..., description="EV for each action")

    class Config:
        populate_by_name = True


class RangeResponse(BaseModel):
    """Response containing all ranges for a node."""
    ranges: Dict[str, HandStrategy] = Field(..., description="Hand strategies keyed by hand notation")


class NodeInfo(BaseModel):
    """Complete information about a decision node."""
    node_id: str = Field(..., description="Unique node identifier")
    player: int = Field(..., description="Acting player number")
    sequence: List[str] = Field(..., description="Action sequence leading to this node")
    actions: List[Action] = Field(..., description="Available actions at this node")
    ranges: Dict[str, HandStrategy] = Field(..., description="Hand strategies")


class NodeListResponse(BaseModel):
    """Response listing all available nodes."""
    nodes: List[str] = Field(..., description="List of node IDs")
    count: int = Field(..., description="Total number of nodes")


class FilteredRangeResponse(BaseModel):
    """Response containing filtered hands for a specific action."""
    action: str = Field(..., description="The action being filtered for")
    hands: Dict[str, float] = Field(..., description="Hand frequencies for this action")
    count: int = Field(..., description="Number of hands with non-zero frequency")
