# Problem 13

Given a string `s`, partition `s` such that every substring of the partition is a palindrome. Return the minimum number of cuts needed to make this partition.

Example:
Input: `s = "aab"`
Output: `1`

Explanation:
Partition: ["aa", "b"] → 1 cut.

Constraints:
- The length of `s` is less than 1000.
- `s` contains only lowercase English letters.

Boilerplate code:
```python
def min_cut_palindrome_partitioning(s):
    ...