def merge_sorted_lists(list1, list2):
    merged_list = []
    i1 = 0
    i2 = 0
    while(i1 < len(list1) and i2 < len(list2)):
        if list1[i1] <= list2[i2]:
            merged_list.append(list1[i1])
            i1 += 1
        else:
            merged_list.append(list2[i2])
            i2 += 1
    while(i1 < len(list1)):
        merged_list.append(list1[i1])
        i1 += 1
    while(i2 < len(list2)):
        merged_list.append(list2[i2])
        i2 += 1
    return merged_list
