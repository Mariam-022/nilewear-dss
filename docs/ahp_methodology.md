# AHP part: slide content and talking points (NileWear)

## Selected Technique: AHP

AHP turns management judgments into criteria weights. It uses pairwise comparisons on the Saaty 1-9 scale and provides a Consistency Ratio to validate the judgments.

## Calculation steps

1. Build the pairwise comparison matrix.
2. Calculate column sums.
3. Normalize each column by dividing entries by its sum.
4. Average each row to obtain criterion weights.
5. Calculate λmax, CI, and CR.

## Results

| Criterion | Weight | % |
|---|---:|---:|
| Cost | 0.3186 | 31.86 |
| Time | 0.3186 | 31.86 |
| Delay | 0.1841 | 18.41 |
| Rating | 0.1100 | 11.00 |
| API | 0.0687 | 6.87 |

λmax = 5.0364, CI = 0.0091, RI = 1.12, and CR = 0.0081, so the judgments are consistent.
