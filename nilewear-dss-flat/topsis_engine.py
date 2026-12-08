"""
topsis_engine.py -- TOPSIS engine (Role 3).
Working reference implementation; the TOPSIS owner reviews and owns this file.
"""
import numpy as np


def calculate_topsis(decision_matrix, weights, criteria_types):
    """
    1. Vector normalization      r_ij = x_ij / sqrt(sum_i x_ij^2)
    2. Weighted matrix           v_ij = w_j * r_ij
    3. Ideal (A+) / anti-ideal (A-)  (cost: min is best, benefit: max is best)
    4. Distances S+ and S-       (Euclidean)
    5. Closeness                 C = S- / (S+ + S-)
    6. Rank by C (descending)
    """
    x = np.array(decision_matrix, dtype=float)
    w = np.array(weights, dtype=float)
    w = w / w.sum()
    if x.shape[1] != len(w) or len(criteria_types) != len(w):
        raise ValueError("Matrix columns, weights and criteria types must match.")

    denom = np.sqrt((x ** 2).sum(axis=0))
    denom = np.where(denom == 0, 1e-12, denom)
    norm = x / denom
    weighted = norm * w

    ideal_best = np.zeros(x.shape[1])
    ideal_worst = np.zeros(x.shape[1])
    for j, t in enumerate(criteria_types):
        col = weighted[:, j]
        if t.lower() == "cost":
            ideal_best[j], ideal_worst[j] = col.min(), col.max()
        elif t.lower() == "benefit":
            ideal_best[j], ideal_worst[j] = col.max(), col.min()
        else:
            raise ValueError("Criteria type must be 'cost' or 'benefit'.")

    s_plus = np.sqrt(((weighted - ideal_best) ** 2).sum(axis=1))
    s_minus = np.sqrt(((weighted - ideal_worst) ** 2).sum(axis=1))
    total = s_plus + s_minus
    closeness = np.where(total == 0, 0.0, s_minus / np.where(total == 0, 1, total))
    ranks = np.argsort(np.argsort(-closeness)) + 1

    return {"norm_matrix": norm, "weighted_matrix": weighted,
            "ideal_best": ideal_best, "ideal_worst": ideal_worst,
            "s_plus": s_plus, "s_minus": s_minus,
            "closeness": closeness, "ranks": ranks}
