def max_difference(nums):
    max_diff = -1
    
    for i in range(len(nums)):
        for j in range(i+1, len(nums)):
            diff = nums[j] - nums[i]
            if diff > max_diff:
                max_diff = diff
                
    return max_diff
