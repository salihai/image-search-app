"""Qdrant vector database operations for product image search."""

import logging
import uuid
from typing import Any, Dict, List, Optional

from qdrant_client import QdrantClient
from qdrant_client.http.models import (
    Distance,
    VectorParams,
)

from app.config import settings

logger = logging.getLogger(__name__)

# Singleton client
_client: Optional[QdrantClient] = None


def get_client() -> QdrantClient:
    """Get or create a Qdrant client connection."""
    global _client
    if _client is None:
        kwargs = {"url": settings.QDRANT_URL, "timeout": 30}
        if settings.QDRANT_API_KEY:
            kwargs["api_key"] = settings.QDRANT_API_KEY
        _client = QdrantClient(**kwargs)
        logger.info("Connected to Qdrant at %s", settings.QDRANT_URL)
    return _client


def ensure_collection(vector_size: int = 512) -> None:
    """Create the collection if it doesn't exist.

    Args:
        vector_size: Dimension of the embedding vectors (512 for clip-ViT-B-32).
    """
    client = get_client()
    collections = [c.name for c in client.get_collections().collections]

    if settings.QDRANT_COLLECTION not in collections:
        client.create_collection(
            collection_name=settings.QDRANT_COLLECTION,
            vectors_config=VectorParams(
                size=vector_size,
                distance=Distance.COSINE,
            ),
        )
        logger.info(
            "Created collection '%s' (dim=%d, cosine)",
            settings.QDRANT_COLLECTION,
            vector_size,
        )
    else:
        logger.info("Collection '%s' already exists.", settings.QDRANT_COLLECTION)


def search_similar(
    vector: List[float],
    limit: int = 10,
    score_threshold: Optional[float] = None,
) -> List[Dict[str, Any]]:
    """Search for similar product vectors.

    Args:
        vector: The query embedding vector.
        limit: Maximum number of results.
        score_threshold: Minimum similarity score (cosine). Defaults to SIMILAR_THRESHOLD.

    Returns:
        List of dicts with keys: id, score, payload.
    """
    client = get_client()
    if score_threshold is None:
        score_threshold = settings.SIMILAR_THRESHOLD

    results = client.query_points(
        collection_name=settings.QDRANT_COLLECTION,
        query=vector,
        limit=limit,
        score_threshold=score_threshold,
    )

    return [
        {
            "id": hit.id,
            "score": hit.score,
            "payload": hit.payload,
        }
        for hit in results.points
    ]


def get_collection_stats() -> Dict[str, Any]:
    """Return basic stats about the collection."""
    client = get_client()
    try:
        info = client.get_collection(settings.QDRANT_COLLECTION)
        # Ensure we get a string for status, whether it's an Enum or string
        status = info.status
        if hasattr(status, "value"):
            status = status.value
            
        return {
            "collection": settings.QDRANT_COLLECTION,
            "vectors_count": getattr(info, "vectors_count", 0),
            "points_count": getattr(info, "points_count", 0),
            "status": str(status),
        }
    except Exception as e:
        logger.error("Error getting collection stats: %s", e)
        return {"error": str(e), "points_count": "?", "status": "Hata"}
