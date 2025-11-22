"""
API routes for node operations.
"""

from fastapi import APIRouter, HTTPException, Path
from typing import Dict, Any

from backend.models.schemas import (
    NodeListResponse,
    NodeInfo,
    RangeResponse,
    FilteredRangeResponse
)
from backend.services.node_service import node_service

router = APIRouter(prefix="/api", tags=["nodes"])


@router.get("/nodes", response_model=NodeListResponse)
async def get_all_nodes():
    """
    Get list of all available node IDs.

    Returns:
        NodeListResponse with list of node IDs and count
    """
    node_ids = node_service.get_all_node_ids()
    return NodeListResponse(
        nodes=node_ids,
        count=len(node_ids)
    )


@router.get("/node/{node_id}", response_model=Dict[str, Any])
async def get_node(
    node_id: str = Path(..., description="Unique node identifier")
):
    """
    Get complete node information including ranges.

    Args:
        node_id: Unique node identifier

    Returns:
        Complete node data with player, sequence, actions, and ranges
    """
    node = node_service.get_node(node_id)

    if not node:
        raise HTTPException(
            status_code=404,
            detail=f"Node '{node_id}' not found"
        )

    # Return node with its ID
    return {
        "node_id": node_id,
        **node
    }


@router.get("/node/{node_id}/range", response_model=RangeResponse)
async def get_node_range(
    node_id: str = Path(..., description="Unique node identifier")
):
    """
    Get only the ranges for a specific node.

    Args:
        node_id: Unique node identifier

    Returns:
        RangeResponse with hand strategies
    """
    ranges = node_service.get_node_range(node_id)

    if ranges is None:
        raise HTTPException(
            status_code=404,
            detail=f"Node '{node_id}' not found"
        )

    return RangeResponse(ranges=ranges)


@router.get("/node/{node_id}/action/{action}", response_model=FilteredRangeResponse)
async def get_filtered_range(
    node_id: str = Path(..., description="Unique node identifier"),
    action: str = Path(..., description="Action to filter by (fold/call/raise)")
):
    """
    Get hands that take a specific action with their frequencies.

    Args:
        node_id: Unique node identifier
        action: Action to filter by (fold, call, raise, allin)

    Returns:
        FilteredRangeResponse with hands and their frequencies for the action
    """
    filtered = node_service.get_filtered_range(node_id, action)

    if filtered is None:
        raise HTTPException(
            status_code=404,
            detail=f"Node '{node_id}' not found"
        )

    return FilteredRangeResponse(
        action=action,
        hands=filtered,
        count=len(filtered)
    )


@router.get("/health")
async def health_check():
    """
    Health check endpoint.

    Returns:
        Status information
    """
    return {
        "status": "healthy",
        "nodes_loaded": node_service.is_loaded(),
        "node_count": len(node_service.get_all_node_ids())
    }
