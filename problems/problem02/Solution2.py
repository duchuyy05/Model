def count_vowels(s):
    count = 0
    vowels = set("aeiouAEIOU")
    for letter in s:
        if letter in vowels:
            count += 1
    return count
