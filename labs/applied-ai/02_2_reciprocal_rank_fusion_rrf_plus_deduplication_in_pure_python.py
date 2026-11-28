from collections import defaultdict

def reciprocal_rank_fusion(
    ranked_lists: list[list[dict]],
    id_key: str = "chunk_id",
    k: int = 60,
    top_n: int = 10,
) -> list[dict]:
    '''
    Fuses multiple ranked retrieval lists (e.g., BM25 + Dense Vector) without score calibration.
    Formula: RRF_score(d) = sum_{r in retrievers} 1 / (k + rank_r(d))  where rank_r is 1-based.
    '''
    rrf_scores: dict[str, float] = defaultdict(float)
    doc_store: dict[str, dict] = {}

    for results in ranked_lists:
        seen_in_list: set[str] = set()
        for rank_idx, item in enumerate(results, start=1):
            doc_id = item[id_key]
            if doc_id in seen_in_list:
                continue  # Guard against duplicate items within the same retriever list
            seen_in_list.add(doc_id)
            rrf_scores[doc_id] += 1.0 / (k + rank_idx)
            if doc_id not in doc_store:
                doc_store[doc_id] = dict(item)

    sorted_ids = sorted(rrf_scores, key=lambda cid: (-rrf_scores[cid], cid))[:top_n]
    return [{**doc_store[cid], "rrf_score": round(rrf_scores[cid], 6)} for cid in sorted_ids]
