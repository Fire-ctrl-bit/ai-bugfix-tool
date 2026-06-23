"""
进阶型示例 - 逻辑错误：off-by-one（差一错误）
二分查找算法
"""
def binary_search(arr, target):
    left = 0
    right = len(arr)  # 逻辑错误：应为 len(arr) - 1
    while left <= right:
        mid = (left + right) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return -1

arr = [1, 3, 5, 7, 9, 11, 13]
print(f"查找7的位置: {binary_search(arr, 7)}")
print(f"查找13的位置: {binary_search(arr, 13)}")
