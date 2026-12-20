def is_overlap(rect1, rect2):
    if (rect1[0] <= (rect2[0] + rect2[2]) and
    	(rect1[0] + rect1[2]) >= rect2[0] and
    	rect1[1] <= (rect2[1] + rect2[3]) and
    	(rect1[1] + rect1[3]) >= rect2[1]):
        return True
    return False

rect1 = (5, 5, 5, 5)
rect2 = (0, 0, 5, 5)

print(is_overlap(rect1, rect2))  # False
