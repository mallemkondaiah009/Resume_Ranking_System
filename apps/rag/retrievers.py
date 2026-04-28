from collections import defaultdict
from typing import Any

from asgiref.sync import sync_to_async
from pgvector.django import CosineDistance

from apps.documents.models import DocumentChunk
from apps.rag.bias import extract_skill_hits, sanitize_text_for_ranking
from apps.rag.embeddings import embed_query


async def semantic_candidate_search(
    *,
    query: str,
    top_k: int = 10,
    required_skills: list[str] | None = None,
    bias_blind: bool = True,
) -> list[dict[str, Any]]:
    return await sync_to_async(semantic_candidate_search_sync)(
        query=query,
        top_k=top_k,
        required_skills=required_skills or [],
        bias_blind=bias_blind,
    )


def semantic_candidate_search_sync(
    *,
    query: str,
    top_k: int = 10,
    required_skills: list[str] | None = None,
    bias_blind: bool = True,
) -> list[dict[str, Any]]:
    required_skills = required_skills or []
    sanitized_query = sanitize_text_for_ranking(query)
    query_embedding = embed_query(sanitized_query)

    chunk_limit = max(top_k * 6, 20)
    chunks = list(
        DocumentChunk.objects.select_related("candidate", "document")
        .filter(embedding__isnull=False)
        .annotate(distance=CosineDistance("embedding", query_embedding))
        .order_by("distance")[:chunk_limit]
    )

    grouped: dict[int, dict[str, Any]] = {}
    evidence_by_candidate: dict[int, list[str]] = defaultdict(list)

    for chunk in chunks:
        candidate = chunk.candidate
        semantic_score = max(0.0, 1.0 - float(chunk.distance or 1.0))
        matched_skills = extract_skill_hits(
            " ".join([chunk.sanitized_text, " ".join(candidate.skill_tags or [])]),
            required_skills or None,
        )

        current = grouped.get(candidate.id)
        if current is None:
            current = {
                "candidate_id": candidate.id,
                "candidate_label": candidate.bias_blind_label if bias_blind else candidate.display_name,
                "current_title": "" if bias_blind else candidate.current_title,
                "semantic_score": semantic_score,
                "matched_skills": set(matched_skills),
                "skill_match_score": 0.0,
                "evidence": [],
            }
            grouped[candidate.id] = current
        else:
            current["semantic_score"] = max(current["semantic_score"], semantic_score)
            current["matched_skills"].update(matched_skills)

        evidence_text = chunk.sanitized_text if bias_blind else chunk.text
        if len(evidence_by_candidate[candidate.id]) < 4:
            evidence_by_candidate[candidate.id].append(evidence_text[:900])

    results = []
    for candidate_id, item in grouped.items():
        matched = sorted(item["matched_skills"], key=str.lower)
        item["matched_skills"] = matched
        item["skill_match_score"] = (len(matched) / len(required_skills)) if required_skills else 1.0
        item["evidence"] = evidence_by_candidate[candidate_id]
        item["combined_score"] = round(item["semantic_score"] * 0.7 + item["skill_match_score"] * 0.3, 4)
        results.append(item)

    return sorted(results, key=lambda row: row["combined_score"], reverse=True)[:top_k]

