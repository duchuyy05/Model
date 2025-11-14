def longest_consecutive(nums):
    max_length = 0
    curr_length = 0
    seen = set()
    for num in nums:
        if num not in seen:
            seen.add(num)
            start = num
            while (start + 1) in seen and (start - 1) in seen:
                seen.remove(start + 1)
                seen.remove(start - 1)
                start += 1
            curr_length = start + 1
            if curr_length > max_length:
                max_length = curr_length
    return max_length
