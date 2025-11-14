def sum_of_primes_less_than_n(n): 
    if n < 2: 
        return 0
  
    primes = [True] * (n+1) 
    p = 2
    while (p * p <= n): 
        if (primes[p] == True): 
            for i in range(p * 2, n+1, p): 
                primes[i] = False
        p += 1
  
    result = 0
    for p in range(2, n): 
        if primes[p]: 
            result += p
    return result
