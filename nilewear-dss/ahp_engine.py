"""
ahp_engine.py  --  AHP (Analytical Hierarchy Process) engine, fully dynamic.

Role 2 of the NileWear DSS project:
  * Pairwise comparison matrix (Saaty 1-9 scale)
  * Criteria weights
  * Consistency check (lambda_max, CI, RI, CR)

Any change in criteria / judgments is reflected immediately.
The weights returned here are the input of the TOPSIS module.
"""
import json
import numpy as np

# Saaty scale (meaning of each intensity)
SAATY_SCALE = {
    1: "Equal importance",
    2: "Weak / slight",
    3: "Moderate importance",
    4: "Moderate plus",
    5: "Strong importance",
    6: "Strong plus",
    7: "Very strong importance",
    8: "Very, very strong",
    9: "Extreme importance",
}

# Random Index (Saaty) for n = 1..10
RI_TABLE = {1: 0.00, 2: 0.00, 3: 0.58, 4: 0.90, 5: 1.12,
            6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49}

CR_THRESHOLD = 0.10


# ----------------------------------------------------------------------
# Building / validating the pairwise matrix
# ----------------------------------------------------------------------
def build_matrix_from_judgments(n, judgments):
    """
    Build a full reciprocal matrix from upper-triangle judgments.
    judgments: dict {(i, j): value} for i < j, value = how many times
    criterion i is more important than j (use 1/3 etc. if j is more important).
    """
    A = np.ones((n, n), dtype=float)
    for (i, j), v in judgments.items():
        if not i < j:
            raise ValueError("Judgment keys must satisfy i < j.")
        if v <= 0:
            raise ValueError("Judgments must be positive.")
        A[i, j] = v
        A[j, i] = 1.0 / v
    return A


def validate_matrix(matrix, tol=1e-2):
    """Return a list of problems (empty list = matrix is valid)."""
    A = np.array(matrix, dtype=float)
    problems = []
    if A.ndim != 2 or A.shape[0] != A.shape[1]:
        return ["Matrix must be square (n x n)."]
    n = A.shape[0]
    if n < 2:
        problems.append("At least 2 criteria are required.")
    if n > 10:
        problems.append("RI table is defined for up to 10 criteria.")
    if np.any(A <= 0):
        problems.append("All entries must be positive.")
        return problems
    if not np.allclose(np.diag(A), 1.0):
        problems.append("Diagonal entries must equal 1.")
    # reciprocal property a_ji = 1 / a_ij  (tolerance allows 0.3333 vs 1/3)
    if not np.allclose(A * A.T, 1.0, atol=tol):
        problems.append("Matrix must be reciprocal (a_ji = 1 / a_ij).")
    return problems


# ----------------------------------------------------------------------
# Core AHP computation
# ----------------------------------------------------------------------
def calculate_ahp(pairwise_matrix):
    """
    Steps:
      1. Column sums
      2. Normalize each column (divide by its sum)
      3. Weights = row average of normalized matrix
      4. Weighted sum vector = A @ w ;  lambda_max = mean( (A w)_i / w_i )
      5. CI = (lambda_max - n) / (n - 1)
      6. CR = CI / RI   -> consistent if CR < 0.10
    """
    A = np.array(pairwise_matrix, dtype=float)
    problems = validate_matrix(A)
    if problems:
        raise ValueError("; ".join(problems))
    n = A.shape[0]

    col_sums = A.sum(axis=0)
    normalized = A / col_sums
    weights = normalized.mean(axis=1)

    weighted_sum = A @ weights
    ratios = weighted_sum / weights
    lambda_max = float(ratios.mean())

    ci = (lambda_max - n) / (n - 1)
    ri = RI_TABLE[n]
    cr = ci / ri if ri > 0 else 0.0      # n = 2 is always consistent

    # cross-check with the principal eigenvector method
    vals, vecs = np.linalg.eig(A)
    k = int(np.argmax(vals.real))
    eig_w = np.abs(vecs[:, k].real)
    eig_w = eig_w / eig_w.sum()

    return {
        "n": n,
        "col_sums": col_sums,
        "normalized_matrix": normalized,
        "weights": weights,
        "weighted_sum_vector": weighted_sum,
        "ratios": ratios,
        "lambda_max": lambda_max,
        "ci": float(ci),
        "ri": float(ri),
        "cr": float(cr),
        "is_consistent": bool(cr < CR_THRESHOLD),
        "eigen_weights": eig_w,
        "ranks": (np.argsort(np.argsort(-weights)) + 1),
    }


def most_inconsistent_judgment(pairwise_matrix, weights):
    """
    Help the user fix an inconsistent matrix: return (i, j, a_ij, implied)
    for the judgment that deviates most from the implied ratio w_i / w_j.
    """
    A = np.array(pairwise_matrix, dtype=float)
    w = np.array(weights, dtype=float)
    n = len(w)
    worst, best_dev = None, -1.0
    for i in range(n):
        for j in range(i + 1, n):
            implied = w[i] / w[j]
            dev = abs(np.log(A[i, j] / implied))
            if dev > best_dev:
                best_dev, worst = dev, (i, j, float(A[i, j]), float(implied))
    return worst


# ----------------------------------------------------------------------
# Data loading
# ----------------------------------------------------------------------
def load_case(path="data/case.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# ----------------------------------------------------------------------
# Command-line report (useful for checking the numbers for the slides)
# ----------------------------------------------------------------------
def print_report(criteria, matrix):
    import pandas as pd
    pd.set_option("display.width", 120)
    r = calculate_ahp(matrix)
    print("Pairwise matrix:")
    print(pd.DataFrame(matrix, index=criteria, columns=criteria).round(4))
    print("\nColumn sums:", np.round(r["col_sums"], 4))
    print("\nNormalized matrix:")
    print(pd.DataFrame(r["normalized_matrix"], index=criteria, columns=criteria).round(4))
    print("\nWeights (row average):")
    for c, w in zip(criteria, r["weights"]):
        print(f"  {c:10s} {w:.4f}  ({w*100:.2f}%)")
    print(f"\nlambda_max = {r['lambda_max']:.4f}")
    print(f"CI         = {r['ci']:.4f}")
    print(f"RI (n={r['n']}) = {r['ri']}")
    print(f"CR         = {r['cr']:.4f} -> "
          f"{'Consistent (< 0.10)' if r['is_consistent'] else 'Inconsistent (>= 0.10)'}")
    return r


if __name__ == "__main__":
    import sys
    case = load_case(sys.argv[1] if len(sys.argv) > 1 else "data/case.json")
    print_report(case["criteria"], case["ahp"])
