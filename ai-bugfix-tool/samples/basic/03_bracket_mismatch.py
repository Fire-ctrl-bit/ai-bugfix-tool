"""
基础型示例 - 语法错误：括号不匹配
计算圆的面积
"""
import math

def circle_area(radius):
    area = math.pi * (radius ** 2  # 缺少右括号
    return area

radii = [1, 2, 3, 4, 5]
for r in radii:
    print(f"半径{r}的面积: {circle_area(r)}")
