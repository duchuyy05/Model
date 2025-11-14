# Problem 11

Given a string `s` containing just the characters `'('`, `')'`, `'{'`, `'}'`, `'['`, `']'`, determine if the input string is valid. A string is valid if:
- Open brackets are closed by the same type of brackets.
- Open brackets are closed in the correct order.
- Every close bracket has a corresponding open bracket of the same type.

Example:
Input: `s = "()[]{}"`
Output: `True`

Constraints:
- The length of `s` is less than 1000.
- `s` contains only these six characters.

Boilerplate code:
```python
def is_valid_parentheses(s):
    ...