def length_of_longest_substring_two_distinct(s):
    max_length = 0
    left = 0
    right = len(s) - 1
    seen = set()
    while left <= right:
        char = s[left]
        if char in seen:
            seen.remove(char)
        seen.add(char)
        curr_length = right - left + 1
        if curr_length > max_length:
            max_length = curr_length
        left += 1
    return max_length
