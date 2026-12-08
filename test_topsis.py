"""Run:  pytest   (or:  python test_topsis.py)
Checks topsis_engine.py against the hand-calculation tables in
docs/TOPSIS_manual_calculations.md (4 decimals) and against an independent
plain-Python (no NumPy) implementation of the same formulas."""
import math

import numpy as np
import pytest

from ahp_engine import calculate_ahp, load_case
from topsis_engine import calculate_topsis

CASE = load_case()
W = calculate_ahp(CASE["ahp"])["weights"]          # weights from the AHP part
T = calculate_topsis(CASE["matrix"], W, CASE["types"])


def ok(got, expected):
    return np.allclose(np.round(got, 4), expected, atol=1e-12)


def test_weights_from_ahp():
    assert ok(W, [0.3186, 0.3186, 0.1841, 0.1100, 0.0687])


def test_step1_vector_normalization():
    assert ok(T["col_sum_squares"], [13454.0, 16.58, 287.0, 63.57, 307.5])
    assert ok(T["col_norms"], [115.9914, 4.0719, 16.9411, 7.9731, 17.5357])
    assert ok(T["normalized_matrix"], [[0.4742, 0.4421, 0.3542, 0.5519, 0.5418],
                                       [0.4311, 0.3684, 0.4132, 0.5142, 0.5132],
                                       [0.6466, 0.6140, 0.5313, 0.4766, 0.4847],
                                       [0.4138, 0.5403, 0.6493, 0.4515, 0.4562]])


def test_step2_weighted_matrix():
    assert ok(T["weighted_matrix"], [[0.1511, 0.1408, 0.0652, 0.0607, 0.0372],
                                     [0.1373, 0.1174, 0.0761, 0.0566, 0.0352],
                                     [0.2060, 0.1956, 0.0978, 0.0524, 0.0333],
                                     [0.1318, 0.1721, 0.1195, 0.0497, 0.0313]])


def test_step3_ideal_solutions():
    assert ok(T["ideal_best"], [0.1318, 0.1174, 0.0652, 0.0607, 0.0372])
    assert ok(T["ideal_worst"], [0.2060, 0.1956, 0.1195, 0.0497, 0.0313])


def test_step4_distances():
    assert ok(T["dist_best_sq"].sum(axis=1) * 1e4, [9.2071, 1.6926, 127.6939, 61.0906])
    assert ok(T["dist_worst_sq"].sum(axis=1) * 1e4, [91.2700, 127.9057, 4.8389, 60.5120])
    assert ok(T["s_pos"], [0.0303, 0.0130, 0.1130, 0.0782])
    assert ok(T["s_neg"], [0.0955, 0.1131, 0.0220, 0.0778])


def test_step5_closeness_and_ranking():
    assert ok(T["closeness"], [0.7589, 0.8968, 0.1629, 0.4988])
    assert list(T["ranks"]) == [2, 1, 4, 3]         # Mylerz > Bosta > J&T > Aramex


def test_matches_plain_python_implementation():
    X, types = CASE["matrix"], CASE["types"]
    m, n = len(X), len(X[0])
    norms = [math.sqrt(sum(X[i][j] ** 2 for i in range(m))) for j in range(n)]
    V = [[W[j] * X[i][j] / norms[j] for j in range(n)] for i in range(m)]
    col = lambda j: [V[i][j] for i in range(m)]
    best = [max(col(j)) if types[j] == "benefit" else min(col(j)) for j in range(n)]
    worst = [min(col(j)) if types[j] == "benefit" else max(col(j)) for j in range(n)]
    for i in range(m):
        sp = math.sqrt(sum((V[i][j] - best[j]) ** 2 for j in range(n)))
        sn = math.sqrt(sum((V[i][j] - worst[j]) ** 2 for j in range(n)))
        assert abs(sn / (sp + sn) - T["closeness"][i]) < 1e-12


def test_identical_alternatives_get_half():
    same = calculate_topsis([[1, 1], [1, 1]], [0.5, 0.5], ["benefit", "cost"])
    assert np.allclose(same["closeness"], 0.5)


@pytest.mark.parametrize("bad", [[[1, 0], [2, 3]], [[1, 2], [3, float("nan")]]])
def test_invalid_matrix_rejected(bad):
    with pytest.raises(ValueError):
        calculate_topsis(bad, [0.5, 0.5], ["benefit", "cost"])


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
