def calculate_total(prices):
    total = 0
    for i in prices:
        total = total + i
    
    unused_variable = 100
    
    return total

print("Result: " + calculate_total([1, 2, 3]))
