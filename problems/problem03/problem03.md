# Problem 3

Given a list of integers `nums`, return the maximum difference between two elements in the list, where the smaller element comes before the larger element. If no such pair exists, return -1.

Example:
Input: `nums = [2, 3, 1, 7, 4]`
Output: `5`

Explanation:
The maximum difference is 7 - 2 = 5 (element at index 0 is smaller than element at index 3).

Constraints:
- The length of `nums` is less than 10000.
- Each element in `nums` is an integer between -10000 and 10000.

Boilerplate code:
```python
def max_difference(nums):
    ...