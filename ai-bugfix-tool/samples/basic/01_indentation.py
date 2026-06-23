# 基础型示例：缩进错误
# 计算学生的平均成绩


def calculate_average(scores):
    total = sum(scores)
    count = len(scores)
      average = total / count  # 缩进错误：多了额外空格，与其他语句缩进不一致
    return average


# 测试
scores = [85, 90, 78, 92, 88]
avg = calculate_average(scores)
print(f"平均成绩: {avg}")
