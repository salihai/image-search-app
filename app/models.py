"""Pydantic models for API request/response schemas."""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class ProductOut(BaseModel):
    """Product data returned in API responses."""

    id: str
    brand: Optional[str] = ""
    name: Optional[str] = ""
    description: Optional[str] = ""
    category: Optional[str] = ""
    image_path: str
    score: Optional[float] = None


class SearchResponse(BaseModel):
    """Response schema for the /api/search endpoint."""

    exact_matches: List[ProductOut]
    similar_products: List[ProductOut]
    query_time_ms: float


class StatsResponse(BaseModel):
    """Response schema for /api/stats endpoint."""

    vectors_in_qdrant: Dict[str, Any]
