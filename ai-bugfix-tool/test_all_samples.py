"""批量测试所有8个示例代码库"""
import sys
import io
import json
import time
import requests

# 强制UTF-8输出，避免Windows GBK终端编码错误
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

sys.path.insert(0, '.')

SAMPLES = [
    ("basic/01_indentation.py", "01_indentation"),
    ("basic/02_missing_colon.py", "02_missing_colon"),
    ("basic/03_bracket_mismatch.py", "03_bracket_mismatch"),
    ("intermediate/01_off_by_one.py", "01_off_by_one"),
    ("intermediate/02_wrong_operator.py", "02_wrong_operator"),
    ("intermediate/03_infinite_loop.py", "03_infinite_loop"),
    ("comprehensive/01_student_grade.py", "01_student_grade"),
    ("comprehensive/02_file_processor.py", "02_file_processor"),
]

BASE = "http://localhost:5000"

print("=" * 70)
print("  开始批量测试8个示例代码库")
print("=" * 70)

passed = 0
failed = 0

for i, (sample_id, name) in enumerate(SAMPLES, 1):
    print(f"\n[{i}/8] 测试 {name} ...")

    # 读取示例代码
    try:
        resp = requests.get(f"{BASE}/api/samples/{sample_id}")
        code = resp.json()["code"]
    except Exception as e:
        print(f"  [FAIL] 读取示例失败: {e}")
        failed += 1
        continue

    # 调用分析接口
    try:
        resp = requests.post(
            f"{BASE}/api/analyze",
            json={"code": code, "code_name": name},
            timeout=90,
        )
        data = resp.json()
    except Exception as e:
        print(f"  [FAIL] 请求失败: {e}")
        failed += 1
        continue

    if "error" in data:
        print(f"  [FAIL] 返回错误: {data['error'][:100]}")
        failed += 1
        continue

    # 检查结果
    bug_count = data.get("bug_count", 0)
    has_bugs = data.get("has_bugs", True)
    fixed_code = data.get("fixed_code", "")
    summary = data.get("summary", "")

    print(f"  Bug数量: {bug_count}")
    print(f"  总结: {summary[:80]}")

    if fixed_code and len(fixed_code) > 10:
        print(f"  修复代码长度: {len(fixed_code)} 字符")
        print(f"  [OK] 测试通过")
        passed += 1
    else:
        print(f"  [FAIL] 修复代码为空或过短")
        failed += 1

    # 避免请求过快
    if i < len(SAMPLES):
        time.sleep(2)

print(f"\n{'=' * 70}")
print(f"  测试完成: {passed} 通过, {failed} 失败 (共{len(SAMPLES)}个)")
print(f"{'=' * 70}")
