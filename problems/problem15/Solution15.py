def word_ladder_length(words):
    queue = []
    result = float("inf")
    for i in range(len(words)):
        queue.append((i, [words[i]]))
    
    while queue:
        index, path = queue.pop(0)
        if len(path) > 1 and path[-2] == path[-1]:
            continue
        elif path[-1] == words[-1]:
            if len(path) < result:
                result = len(path)
        for char in 'abcdefghijklmnopqrstuvwxyz':
            new_word = path[-1][0:i] + char + path[-1][i+1:]
            if new_word in words:
                queue.append((index, path + [(new_word)]))

    return result
