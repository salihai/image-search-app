"""Matching logic: classify search results into exact matches and similar products."""

from typing import Any, Dict, List, Tuple

from app.config import settings


def classify_results(
    results: List[Dict[str, Any]],
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Classify search results into exact matches and similar products.

    Args:
        results: List of search results from Qdrant, each with 'score' and 'product_id'.

    Returns:
        A tuple of (exact_matches, similar_products).
        - exact_matches: products with score >= EXACT_MATCH_THRESHOLD
        - similar_products: products with SIMILAR_THRESHOLD <= score < EXACT_MATCH_THRESHOLD
    """
    exact_matches = []
    similar_products = []

    for result in results:
        score = result.get("score", 0)
        if score >= settings.EXACT_MATCH_THRESHOLD:
            exact_matches.append(result)
        elif score >= settings.SIMILAR_THRESHOLD:
            similar_products.append(result)

    # Sort both lists by score descending
    exact_matches.sort(key=lambda x: x["score"], reverse=True)
    similar_products.sort(key=lambda x: x["score"], reverse=True)

    return exact_matches, similar_products
