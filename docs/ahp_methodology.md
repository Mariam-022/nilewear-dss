# AHP part: slide content and talking points (NileWear)

## Slide: Selected Technique, AHP
- AHP (Analytical Hierarchy Process, Saaty) turns management judgments into criteria weights.
- Input: pairwise comparisons between criteria on the Saaty 1-9 scale.
- Output: weight of each criterion + Consistency Ratio (CR) to prove the judgments are logical.
- Hierarchy: Goal (best courier) → 5 criteria (Cost, Time, Delay, Quality, API) → 4 alternatives.

## Slide: Pairwise comparison matrix (management preferences)

|        | Cost | Time | Delay | Quality | API |
|--------|------|------|-------|---------|-----|
| Cost   | 1    | 1    | 2     | 3       | 4   |
| Time   | 1    | 1    | 2     | 3       | 4   |
| Delay  | 1/2  | 1/2  | 1     | 2       | 3   |
| Quality| 1/3  | 1/3  | 1/2   | 1       | 2   |
| API    | 1/4  | 1/4  | 1/3   | 1/2     | 1   |
| **Sum**| 3.0833 | 3.0833 | 5.8333 | 9.5 | 14 |

## Slide: Calculation steps
1. Column sums (row above).
2. Normalize: divide every entry by its column sum.
3. Weight = average of each row.
4. Weighted sum vector = A × w; λmax = average of (A×w)ᵢ / wᵢ.
5. CI = (λmax − n) / (n − 1);  CR = CI / RI  (RI = 1.12 for n = 5).

## Slide: Results

| Criterion | Weight | % |
|---|---|---|
| Cost (C1) | 0.3186 | 31.86 |
| Time (C2) | 0.3186 | 31.86 |
| Delay (C3) | 0.1841 | 18.41 |
| Quality (C4) | 0.1100 | 11.00 |
| API (C5) | 0.0687 | 6.87 |

λmax = 5.0364, CI = 0.0091, RI = 1.12, **CR = 0.0081 < 0.10 → consistent**.

Reading: cost and speed together carry about 64% of the decision, so the management
priority is cheap and fast delivery; API integration matters least.

## Comparison between the two techniques (AHP side)
- AHP answers "how important is each criterion?" (subjective judgments, pairwise).
- TOPSIS answers "which alternative is closest to the ideal?" (uses measured data).
- AHP feeds its weights into TOPSIS, so they complement each other.

## Limitations (AHP side)
- Judgments reflect one management view; another manager gives other weights.
- Saaty scale values are subjective; CR only checks logical consistency, not correctness.
- Numbers are illustrative, not official courier data.

## Likely questions
- Why CR < 0.10? Saaty's accepted threshold; above it, judgments contradict each other.
- Why RI = 1.12? Average CI of random reciprocal matrices of size 5 (Saaty's table).
- Why are Cost and Time equal? Management judged them equally important (value 1).
