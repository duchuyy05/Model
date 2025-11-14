# Problem 14

Given a binary tree represented as a nested list: `[value, left_subtree, right_subtree]`. If a node is null, it is represented as `None`. Return the maximum depth of the tree.

Example:
Input: `tree = [3, [9, None, None], [20, [15, None, None], [7, None, None]]]`
Output: `3`

Constraints:
- The tree has at most 1000 nodes.
- Values are integers.

Boilerplate code:
```python
def max_depth_binary_tree(tree):
    ...