"""
综合型示例 - 多Bug代码
文件内容处理器，包含语法错误、运行异常、资源管理问题
"""
def process_file(filename):
    # 运行异常风险：文件不存在时未处理，未使用 with 语句
    file = open(filename, "r")
    content = file.read()

    lines = content.split("\n")
    words = content.split()
    chars = len(content)

    # 语法错误：缺少冒号
    max_line = ""
    for line in lines:
        if len(line) > len(max_line)
            max_line = line

    # 逻辑错误：off-by-one，索引从1开始导致越界
    keywords = ["error", "warning", "info"]
    found = {}
    for i in range(1, len(keywords) + 1):
        keyword = keywords[i]
        count = content.lower().count(keyword)
        found[keyword] = count

    file.close()  # 如果前面出错，这行不会执行

    return {
        "lines": len(lines),
        "words": len(words),
        "chars": chars,
        "max_line": max_line,
        "keywords": found,
    }


result = process_file("test.txt")
print(result)
