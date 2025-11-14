def min_cut_palindrome_partitioning(s):
    n = len(s)
    dp = [[False] * (n+1) for _ in range(n+1)]
    
    # Base cases 
    for i in range(n+1): 
        dp[i][i] = True
  
    # Iterate over substrings  
    for l in range(2, n+1): 
        for i in range(n-l + 1): 
            j = i + l - 1
            if s[i] == s[j] and dp[i+1][j-1]: 
                dp[i][j] = True
  
    # Find minimum cuts required 
    min_cuts = n 
    for i in range(len(s)): 
        if dp[0][i]:
            min_cuts = min(min_cuts, i+1)
  
    return min_cuts
