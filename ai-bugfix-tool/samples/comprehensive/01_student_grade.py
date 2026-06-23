"""
综合型示例 - 多Bug代码
学生成绩管理系统，包含语法错误、逻辑错误、运行异常
"""
def process_grades(students):
    results = []
    for student in students
        name = student["name"]
        scores = student["scores"]

        # 逻辑错误：off-by-one，应从0开始遍历
        total = 0
        for i in range(1, len(scores) + 1):
            total += scores[i]

        average = total / len(scores)

        # 语法错误：缺少冒号
        if average >= 90
            grade = "优秀"
        elif average >= 80:
            grade = "良好"
        elif average >= 60
            grade = "及格"
        else:
            grade = "不及格"

        results.append({"name": name, "average": average, "grade": grade})

    return results


students = [
    {"name": "张三", "scores": [85, 90, 78]},
    {"name": "李四", "scores": [92, 88, 95]},
    {"name": "王五", "scores": [55, 60, 58]},
]

for r in process_grades(students):
    print(f"{r['name']}: 平均分{r['average']:.1f}, 等级{r['grade']}")
