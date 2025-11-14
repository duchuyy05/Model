def sum_of_two_largest(nums):
    n = len(nums)
    if n == 0 or n > 2:
        return None
    else:
        return nums[0] + nums[1]
