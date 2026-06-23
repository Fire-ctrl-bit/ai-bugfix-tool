"""
进阶型示例 - 逻辑错误：死循环
倒计时程序，缺少 start 的递减导致无限循环
"""
def countdown(start):
    while start > 0:
        print(f"倒计时: {start}")
        # 缺少 start -= 1，导致死循环
    print("倒计时结束！")

countdown(5)
