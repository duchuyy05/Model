def is_valid_parentheses(s):
    stack = []
    for char in s:
        if char == '(' or char == '{':
            stack.append(char)
        elif char == ')' or char == '}':
            if len(stack) == 0:
                return False
            else:
                stack.pop()
    
    if len(stack) == 0:
        return True
    else:
        return False
