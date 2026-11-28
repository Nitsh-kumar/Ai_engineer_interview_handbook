import numpy as np

def top_k_cosine_similarity(query_vec: np.ndarray, matrix: np.ndarray, k: int = 5) -> list[tuple[int, float]]:
    '''
    Computes exact cosine similarity between query_vec (D,) and matrix (N, D) in O(N*D) vectorized ops,
    using O(N) argpartition instead of O(N log N) full sort. Safely guards against zero-norm vectors.
    '''
    if matrix.size == 0 or k <= 0:
        return []
    q = np.asarray(query_vec, dtype=np.float32)
    m = np.asarray(matrix, dtype=np.float32)

    q_norm = np.linalg.norm(q)
    if q_norm < 1e-12:
        return []
    m_norms = np.linalg.norm(m, axis=1)
    safe_norms = np.where(m_norms < 1e-12, 1.0, m_norms)

    scores = (m @ q) / (safe_norms * q_norm)
    scores = np.where(m_norms < 1e-12, -1.0, scores)

    k_eff = min(k, len(scores))
    top_indices = np.argpartition(-scores, kth=k_eff - 1)[:k_eff]
    top_indices = top_indices[np.argsort(-scores[top_indices])]
    return [(int(idx), float(scores[idx])) for idx in top_indices]
