# NileWear Courier Selection: TOPSIS Manual Calculations

All inputs come from `data/case.json` (Part 1). Weights come from `ahp_engine.py`
applied to the AHP matrix in `case.json`. Every value below is the full-precision
result rounded to **4 decimals** for display. These are exactly the numbers the app
shows, and `test_topsis.py` checks them automatically.

---

## 0. Inputs

### 0.1 Decision matrix X (m = 4 alternatives, n = 5 criteria)

| Alternative | C1 Cost (EGP) | C2 Time (days) | C3 Delay (%) | C4 Service Quality (1–5) | C5 API (1–10) |
|---|---|---|---|---|---|
| A1 Bosta | 55 | 1.8 | 6.0 | 4.4 | 9.5 |
| A2 Mylerz | 50 | 1.5 | 7.0 | 4.1 | 9.0 |
| A3 Aramex | 75 | 2.5 | 9.0 | 3.8 | 8.5 |
| A4 J&T Express | 48 | 2.2 | 11.0 | 3.6 | 8.0 |
| **Type** | Cost (min) | Cost (min) | Cost (min) | Benefit (max) | Benefit (max) |

### 0.2 Weights (from AHP, teammate's part, CR = 0.0081 < 0.10)

| | C1 Cost | C2 Time | C3 Delay | C4 Quality | C5 API | Sum |
|---|---|---|---|---|---|---|
| w | 0.3186 | 0.3186 | 0.1841 | 0.1100 | 0.0687 | 1.0000 |

(Full precision: 0.318604, 0.318604, 0.184114, 0.110006, 0.068672.)

---

## TOPSIS

### Step 1: Vector normalization

$$r_{ij}=\frac{x_{ij}}{\sqrt{\sum_{i} x_{ij}^{2}}}$$

**1a. Squares x², column sums and square roots**

| | Cost | Time | Delay | Quality | API |
|---|---|---|---|---|---|
| Bosta | 3025 | 3.24 | 36 | 19.36 | 90.25 |
| Mylerz | 2500 | 2.25 | 49 | 16.81 | 81.00 |
| Aramex | 5625 | 6.25 | 81 | 14.44 | 72.25 |
| J&T Express | 2304 | 4.84 | 121 | 12.96 | 64.00 |
| **Σ x²** | 13454 | 16.58 | 287 | 63.57 | 307.5 |
| **√Σ x²** | 115.9914 | 4.0719 | 16.9411 | 7.9731 | 17.5357 |

**1b. Normalized matrix R** (each value ÷ its column's √Σx²)

| | Cost | Time | Delay | Quality | API |
|---|---|---|---|---|---|
| Bosta | 0.4742 | 0.4421 | 0.3542 | 0.5519 | 0.5418 |
| Mylerz | 0.4311 | 0.3684 | 0.4132 | 0.5142 | 0.5132 |
| Aramex | 0.6466 | 0.6140 | 0.5313 | 0.4766 | 0.4847 |
| J&T Express | 0.4138 | 0.5403 | 0.6493 | 0.4515 | 0.4562 |

Example: r(Bosta, Cost) = 55 / 115.9914 = **0.4742**.

### Step 2: Weighted normalized matrix V

$$v_{ij}=w_j\cdot r_{ij}$$

| | Cost | Time | Delay | Quality | API |
|---|---|---|---|---|---|
| Bosta | 0.1511 | 0.1408 | 0.0652 | 0.0607 | 0.0372 |
| Mylerz | 0.1373 | 0.1174 | 0.0761 | 0.0566 | 0.0352 |
| Aramex | 0.2060 | 0.1956 | 0.0978 | 0.0524 | 0.0333 |
| J&T Express | 0.1318 | 0.1721 | 0.1195 | 0.0497 | 0.0313 |

Example: v(Bosta, Cost) = 0.3186 × 0.4742 = **0.1511**.

### Step 3: Ideal solution A+ and anti-ideal solution A−

- Cost criteria (C1, C2, C3): A+ = **min** of the column, A− = **max**.
- Benefit criteria (C4, C5): A+ = **max** of the column, A− = **min**.

| | Cost | Time | Delay | Quality | API |
|---|---|---|---|---|---|
| **A+ (ideal)** | 0.1318 (J&T) | 0.1174 (Mylerz) | 0.0652 (Bosta) | 0.0607 (Bosta) | 0.0372 (Bosta) |
| **A− (anti-ideal)** | 0.2060 (Aramex) | 0.1956 (Aramex) | 0.1195 (J&T) | 0.0497 (J&T) | 0.0313 (J&T) |

### Step 4: Euclidean distances

$$S_i^{+}=\sqrt{\sum_j (v_{ij}-A_j^{+})^2}\qquad S_i^{-}=\sqrt{\sum_j (v_{ij}-A_j^{-})^2}$$

The squared differences are tiny, so the tables show them **×10⁻⁴**
(that is, multiplied by 10,000). Example: 3.6970 means 0.00036970.

**4a. (vᵢⱼ − A+ⱼ)² × 10⁻⁴**

| | Cost | Time | Delay | Quality | API | Σ (×10⁻⁴) | **S+** |
|---|---|---|---|---|---|---|---|
| Bosta | 3.6970 | 5.5101 | 0.0000 | 0.0000 | 0.0000 | 9.2071 | **0.0303** |
| Mylerz | 0.3018 | 0.0000 | 1.1811 | 0.1713 | 0.0383 | 1.6926 | **0.0130** |
| Aramex | 55.0019 | 61.2234 | 10.6300 | 0.6853 | 0.1534 | 127.6939 | **0.1130** |
| J&T Express | 0.0000 | 29.9994 | 29.5278 | 1.2183 | 0.3451 | 61.0906 | **0.0782** |

Example: S+(Bosta) = √(9.2071 × 10⁻⁴) = √0.00092071 = **0.0303**.

**4b. (vᵢⱼ − A−ⱼ)² × 10⁻⁴**

| | Cost | Time | Delay | Quality | API | Σ (×10⁻⁴) | **S−** |
|---|---|---|---|---|---|---|---|
| Bosta | 30.1794 | 29.9994 | 29.5278 | 1.2183 | 0.3451 | 91.2700 | **0.0955** |
| Mylerz | 47.1553 | 61.2234 | 18.8978 | 0.4759 | 0.1534 | 127.9057 | **0.1131** |
| Aramex | 0.0000 | 0.0000 | 4.7244 | 0.0761 | 0.0383 | 4.8389 | **0.0220** |
| J&T Express | 55.0019 | 5.5101 | 0.0000 | 0.0000 | 0.0000 | 60.5120 | **0.0778** |

### Step 5: Relative closeness C* and ranking

$$C_i^{*}=\frac{S_i^{-}}{S_i^{+}+S_i^{-}}\qquad (0 \le C^{*} \le 1,\ \text{higher is better})$$

| Alternative | S+ | S− | S+ + S− | **C*** | **Rank** |
|---|---|---|---|---|---|
| Mylerz | 0.0130 | 0.1131 | 0.1261 | **0.8968** | **1** |
| Bosta | 0.0303 | 0.0955 | 0.1259 | **0.7589** | **2** |
| J&T Express | 0.0782 | 0.0778 | 0.1559 | **0.4988** | **3** |
| Aramex | 0.1130 | 0.0220 | 0.1350 | **0.1629** | **4** |

Example: C*(Mylerz) = 0.1131 / 0.1261 = **0.8968**.

**TOPSIS ranking: Mylerz > Bosta > J&T Express > Aramex.**

> **Rounding note (for the defense).** The app and this file round only for display.
> If you redo the whole chain by hand and round *every* intermediate value to
> 4 decimals, the last digit can move slightly. For example, that chain gives
> C* = 0.7583 / 0.8969 / 0.1630 / 0.4990. Using the rounded S values above
> gives C*(Bosta) = 0.0955 / 0.1258 = 0.7591. The ranking never changes.
> The difference (≤ 0.0006) is rounding error, not a calculation error.
> `test_topsis.py` also recomputes TOPSIS with plain Python loops, without NumPy,
> and gets the same C* to 12 decimals.

---

## How to verify in front of the examiner

1. Run `pytest`. All tests should pass: `test_topsis.py` contains every number in
   this document, and `test_ahp.py` checks the AHP weights used here.
2. Run `python topsis_engine.py`. It prints every TOPSIS table above in the terminal.
3. In the app, the TOPSIS page "Step-by-step calculation" section shows the same
   tables in the same order.
