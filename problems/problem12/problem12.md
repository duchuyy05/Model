# Problem 12

Given a list of intervals `intervals`, where `intervals[i] = [start_i, end_i]`, merge all overlapping intervals and return them in sorted order.

Example:
Input: `intervals = [[1,3],[2,6],[8,10],[15,18]]`
Output: `[[1,6],[8,10],[15,18]]`

Explanation:
[1,3] and [2,6] overlap → merge into [1,6].

Constraints:
- The length of `intervals` is less than 10000.
- Each interval satisfies `0 <= start_i < end_i <= 10000`.

Boilerplate code:
```python
def merge_intervals(intervals):
    ...