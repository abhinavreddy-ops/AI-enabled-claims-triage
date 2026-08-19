"""
RAG Service — orchestrates retrieval-augmented generation for claim analysis.

Pipeline:
  1. Generate query embedding from claim description
  2. pgvector cosine similarity search on knowledge_chunks
  3. Retrieve similar claims, policies, settlements from Supabase
  4. Build structured context for the AI engine

Degrades gracefully: returns empty context if Supabase or embeddings are unavailable.
"""

from typing import Optional
from database.supabase_client import get_supabase, is_connected
from services.embedding_service import generate_query_embedding


def retrieve_similar_chunks(query_text: str, source_type: Optional[str] = None, top_k: int = 5) -> list[dict]:
    """
    Retrieve the most similar knowledge chunks using pgvector cosine similarity.
    
    Args:
        query_text: The text to search for similar chunks.
        source_type: Optional filter (claim, policy, settlement, guideline).
        top_k: Number of results to return.
    
    Returns:
        List of matching chunks with metadata, or empty list on failure.
    """
    if not is_connected():
        return []

    embedding = generate_query_embedding(query_text)
    if embedding is None:
        return []

    supabase = get_supabase()
    if supabase is None:
        return []

    try:
        # Use Supabase RPC to call a pgvector similarity function
        # This requires a database function — we'll fall back to direct query
        result = supabase.rpc("match_knowledge_chunks", {
            "query_embedding": embedding,
            "match_count": top_k,
            "filter_source_type": source_type or "",
        }).execute()

        if result.data:
            return result.data
        return []
    except Exception as e:
        print(f"⚠ RAG chunk retrieval failed: {e}")
        return []


def retrieve_similar_claims(claim_type: str, description: str, top_k: int = 5) -> list[dict]:
    """
    Retrieve similar historical claims from Supabase.
    Uses pgvector if available, falls back to type-based filtering.
    """
    if not is_connected():
        return []

    supabase = get_supabase()
    if supabase is None:
        return []

    # Try vector search first
    chunks = retrieve_similar_chunks(description, source_type="claim", top_k=top_k)
    if chunks:
        return chunks

    # Fallback: simple type-based query
    try:
        result = (
            supabase.table("claims")
            .select("*")
            .eq("claim_type", claim_type)
            .limit(top_k)
            .execute()
        )
        return result.data if result.data else []
    except Exception as e:
        print(f"⚠ Similar claims retrieval failed: {e}")
        return []


def retrieve_relevant_policies(policy_number: str = "", claim_type: str = "", top_k: int = 3) -> list[dict]:
    """
    Retrieve relevant policy information.
    Tries exact match on policy_number first, then type-based.
    """
    if not is_connected():
        return []

    supabase = get_supabase()
    if supabase is None:
        return []

    try:
        if policy_number:
            result = (
                supabase.table("policies")
                .select("*")
                .eq("policy_number", policy_number)
                .limit(1)
                .execute()
            )
            if result.data:
                return result.data

        # Fallback: type-based
        if claim_type:
            result = (
                supabase.table("policies")
                .select("*")
                .eq("policy_type", claim_type)
                .eq("status", "Active")
                .limit(top_k)
                .execute()
            )
            return result.data if result.data else []

        return []
    except Exception as e:
        print(f"⚠ Policy retrieval failed: {e}")
        return []


def retrieve_similar_settlements(claim_type: str, claim_amount: float, top_k: int = 3) -> list[dict]:
    """
    Retrieve similar historical settlement cases for comparison.
    """
    if not is_connected():
        return []

    supabase = get_supabase()
    if supabase is None:
        return []

    try:
        # Get settlements of same type, ordered by amount similarity
        result = (
            supabase.table("settlement_cases")
            .select("*")
            .eq("claim_type", claim_type)
            .order("claim_amount", desc=False)
            .limit(top_k * 2)
            .execute()
        )

        if not result.data:
            return []

        # Sort by amount proximity to the current claim
        sorted_cases = sorted(
            result.data,
            key=lambda c: abs(float(c.get("claim_amount", 0)) - claim_amount)
        )
        return sorted_cases[:top_k]
    except Exception as e:
        print(f"⚠ Settlement retrieval failed: {e}")
        return []


def retrieve_past_analyses(claim_id: str) -> list[dict]:
    """
    Retrieve previous analysis results for a claim.
    """
    if not is_connected():
        return []

    supabase = get_supabase()
    if supabase is None:
        return []

    try:
        result = (
            supabase.table("analysis_results")
            .select("*")
            .eq("claim_id", claim_id)
            .order("analyzed_at", desc=True)
            .limit(5)
            .execute()
        )
        return result.data if result.data else []
    except Exception as e:
        print(f"⚠ Past analyses retrieval failed: {e}")
        return []


def build_rag_context(claim_data: dict) -> dict:
    """
    Orchestrate all RAG retrievals and build a unified context dictionary.
    
    This is the main entry point for the RAG pipeline.
    The AI engine receives this context alongside the claim data.
    
    Args:
        claim_data: Dict with claim fields (claim_id, claim_type, description, etc.)
    
    Returns:
        Dict with keys: similar_claims, relevant_policies, similar_settlements, past_analyses
        All values are lists (possibly empty if RAG is unavailable).
    """
    claim_type = claim_data.get("claim_type", "")
    description = claim_data.get("description", "")
    claim_amount = float(claim_data.get("claim_amount", 0))
    policy_number = claim_data.get("policy_number", "")
    claim_id = claim_data.get("claim_id", "")

    context = {
        "similar_claims": [],
        "relevant_policies": [],
        "similar_settlements": [],
        "past_analyses": [],
        "rag_available": is_connected(),
    }

    if not is_connected():
        print("ℹ RAG context: Supabase not available, returning empty context")
        return context

    # Retrieve all context in sequence (could be parallelized later)
    context["similar_claims"] = retrieve_similar_claims(claim_type, description)
    context["relevant_policies"] = retrieve_relevant_policies(policy_number, claim_type)
    context["similar_settlements"] = retrieve_similar_settlements(claim_type, claim_amount)
    context["past_analyses"] = retrieve_past_analyses(claim_id)

    total_items = sum(len(v) for k, v in context.items() if isinstance(v, list))
    print(f"✓ RAG context built: {total_items} items retrieved")

    return context
