"""
进阶型示例 - 逻辑错误：运算符错误
计算购物折扣，final_price 误用加法代替乘法
"""
def calculate_discount(price, member_level):
    if member_level == "gold":
        discount = 0.8
    elif member_level == "silver":
        discount = 0.9
    else:
        discount = 1.0

    final_price = price + discount  # 应为 price * discount
    return final_price

print(calculate_discount(100, "gold"))
