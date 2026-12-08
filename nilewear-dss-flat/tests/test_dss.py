import numpy as np
from ahp_engine import build_matrix_from_judgments, calculate_ahp, load_case, validate_matrix
from topsis_engine import calculate_topsis


def test_ahp_nilewear_weights_and_cr():
    r = calculate_ahp(load_case("data/case.json")["ahp"])
    assert np.allclose(r["col_sums"], [3.0833, 3.0833, 5.8333, 9.5, 14.0], atol=1e-3)
    assert np.allclose(r["weights"], [0.3186, 0.3186, 0.1841, 0.1100, 0.0687], atol=1e-4)
    assert abs(r["lambda_max"] - 5.0364) < 1e-3
    assert abs(r["cr"] - 0.0081) < 1e-3 and r["is_consistent"]


def test_ahp_edge_cases():
    A = build_matrix_from_judgments(3, {(0, 1): 2, (1, 2): 2, (0, 2): 4})
    assert abs(calculate_ahp(A)["cr"]) < 1e-9
    B = build_matrix_from_judgments(3, {(0, 1): 9, (1, 2): 9, (0, 2): 1 / 9})
    assert not calculate_ahp(B)["is_consistent"]
    assert calculate_ahp([[1, 3], [1 / 3, 1]])["cr"] == 0.0
    assert validate_matrix([[1, 2], [2, 1]])


def test_topsis_lecture_example():
    r = calculate_topsis([[120, 8, 7], [100, 7, 9], [140, 9, 8]], [0.30, 0.25, 0.45],
                         ["cost", "benefit", "benefit"])
    assert np.allclose(r["closeness"], [0.317, 0.706, 0.424], atol=0.01)
    assert list(r["ranks"]) == [3, 1, 2]


def test_pipeline_nilewear():
    case = load_case("data/case.json")
    w = calculate_ahp(case["ahp"])["weights"]
    r = calculate_topsis(case["matrix"], w, case["types"])
    order = [case["alternatives"][i] for i in np.argsort(-r["closeness"])]
    assert order == ["Mylerz", "Bosta", "J&T Express", "Aramex"]
