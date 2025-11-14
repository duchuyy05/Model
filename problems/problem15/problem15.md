# Problem 15

Given a list of words `words`, return the shortest transformation sequence from the first word to the last word, using intermediate words from the list. You can change exactly one letter at a time, and each transformed word must exist in the dictionary. If no such sequence exists, return 0.

Note: This is a simplified version — you only need to return the **length** of the shortest sequence.

Example:
Input: `words = ["hit", "hot", "dot", "dog", "lot", "log", "cog"]`
Output: `5`

Explanation:
Sequence: "hit" -> "hot" -> "dot" -> "dog" -> "cog" → 5 words.

Constraints:
- The length of `words` is less than 1000.
- All words have the same length (3 to 10 characters).
- Words contain only lowercase letters.

Boilerplate code:
```python
def word_ladder_length(words):
    ...