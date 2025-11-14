def max_depth_binary_tree(tree):
    if not tree:
        return 0
    
    left_depth = max_depth_binary_tree(tree[1])
    right_depth = max_depth_binary_tree(tree[2])
    
    if left_depth > right_depth:
        return left_depth + 1
    else:
        return right_depth + 1
