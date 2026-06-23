"""
Bug检测与修复服务
调用智谱AI对Python代码进行Bug自动检测、定位、分析和修复
"""
import os
import json
from datetime import datetime
from services.ai_service import ZhipuAIService
from config import RECORDS_FILE, DATA_DIR


SYSTEM_PROMPT = """你是一位专业的Python代码Bug检测与修复专家。你的任务是分析用户提交的Python代码，找出其中的Bug，并给出修复方案。

你需要检测以下四类Bug：
1. 语法错误：缩进错误、符号缺失（冒号、括号、引号）、格式不规范等
2. 逻辑错误：程序运行无报错但结果不符合预期，如算法错误、条件判断错误、运算符错误
3. 运行异常：除零错误、索引越界、数据类型错误、文件读写异常、键不存在等
4. 多Bug综合：一段代码中可能包含多种类型的错误

分析完成后，你必须严格按以下JSON格式输出（不要输出JSON以外的内容）：

```json
{
  "has_bugs": true,
  "bug_count": 2,
  "bugs": [
    {
      "category": "语法错误",
      "location": "第5行",
      "description": "缩进错误，多了一个空格",
      "cause": "Python要求4个空格统一缩进，这里多了一个空格导致缩进不一致",
      "fix_suggestion": "删除多余的缩进空格，改为标准4空格缩进"
    }
  ],
  "fixed_code": "修复后的完整Python代码",
  "summary": "本次共发现2个Bug，包含1个语法错误和1个逻辑错误，已全部修复"
}
```

字段说明：
- has_bugs: 布尔值，代码是否存在Bug
- bug_count: 发现的Bug总数
- bugs: Bug详情列表，每个Bug包含：
  - category: 错误类型（语法错误/逻辑错误/运行异常）
  - location: 错误位置（如"第5行"或"第8-10行"）
  - description: 错误描述
  - cause: 错误原因分析
  - fix_suggestion: 修复建议
- fixed_code: 修复后的完整代码（保留原有注释和结构，仅修复Bug部分）
- summary: 整体分析总结

如果代码没有Bug，输出：
```json
{
  "has_bugs": false,
  "bug_count": 0,
  "bugs": [],
  "fixed_code": "原始代码本身",
  "summary": "代码检查通过，未发现Bug"
}
```

重要规则：
1. 只输出JSON，不要输出其他解释文字
2. fixed_code必须是完整的、可直接运行的Python代码
3. 修复时保持原有代码风格和注释，仅修改有Bug的部分
4. location要精确到行号
5. fixed_code字段的值必须是标准JSON字符串：代码中的换行用\\n表示，引号用\\\"转义，禁止使用三引号\"\"\"或反引号包裹代码
6. 确保输出的JSON可以被json.loads()直接解析，不要在字符串值中出现未转义的控制字符
"""


class BugfixService:
    """Bug检测与修复服务"""

    def __init__(self):
        self.ai = ZhipuAIService()

    def analyze_and_fix(self, code, code_name="未命名代码"):
        """
        分析并修复Python代码中的Bug

        Args:
            code: 待分析的Python代码字符串
            code_name: 代码名称（用于记录）

        Returns:
            dict: 分析结果，包含bugs, fixed_code, summary等字段
        """
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"请分析以下Python代码中的Bug并给出修复方案：\n\n```\n{code}\n```"},
        ]

        result = self.ai.chat_completion_json(messages, temperature=0.2)

        if isinstance(result, str):
            result = self._fallback_result(code, result)

        result = self._ensure_structure(result, code)
        result["original_code"] = code
        result["code_name"] = code_name
        result["analyzed_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        self._save_record(result)
        return result

    @staticmethod
    def _fallback_result(code, raw_text):
        """JSON解析失败时的兜底处理"""
        return {
            "has_bugs": True,
            "bug_count": 0,
            "bugs": [],
            "fixed_code": code,
            "summary": f"AI返回内容无法解析为标准格式，原始回复：{raw_text[:500]}",
        }

    @staticmethod
    def _ensure_structure(result, code):
        """确保结果结构完整"""
        defaults = {
            "has_bugs": True,
            "bug_count": 0,
            "bugs": [],
            "fixed_code": code,
            "summary": "",
        }
        for key, default in defaults.items():
            if key not in result:
                result[key] = default
        result["bug_count"] = len(result.get("bugs", []))
        return result

    @staticmethod
    def _save_record(record):
        """保存分析记录到JSON文件"""
        os.makedirs(DATA_DIR, exist_ok=True)
        records = []
        if os.path.exists(RECORDS_FILE):
            try:
                with open(RECORDS_FILE, "r", encoding="utf-8") as f:
                    records = json.load(f)
            except (json.JSONDecodeError, IOError):
                records = []

        records.append(record)
        with open(RECORDS_FILE, "w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False, indent=2)

    @staticmethod
    def get_records():
        """读取所有历史分析记录"""
        if not os.path.exists(RECORDS_FILE):
            return []
        try:
            with open(RECORDS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []

    @staticmethod
    def export_markdown():
        """导出错误分析记录表为Markdown格式"""
        records = BugfixService.get_records()
        if not records:
            return "# 错误分析记录表\n\n暂无分析记录。"

        lines = [
            "# 代码Bug错误分析记录表",
            "",
            f"> 生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"> 记录总数：{len(records)} 条",
            "",
            "---",
            "",
        ]

        for idx, rec in enumerate(records, 1):
            lines.append(f"## 记录 {idx}：{rec.get('code_name', '未命名')}")
            lines.append("")
            lines.append(f"**分析时间**：{rec.get('analyzed_at', '未知')}")
            lines.append("")
            lines.append(f"**Bug数量**：{rec.get('bug_count', 0)} 个")
            lines.append("")
            lines.append(f"**分析总结**：{rec.get('summary', '无')}")
            lines.append("")

            bugs = rec.get("bugs", [])
            if bugs:
                lines.append("### Bug详情")
                lines.append("")
                lines.append("| 序号 | 错误类型 | 错误位置 | 错误描述 | 错误原因 | 修复建议 |")
                lines.append("|------|----------|----------|----------|----------|----------|")
                for i, bug in enumerate(bugs, 1):
                    lines.append(
                        f"| {i} | {bug.get('category', '')} | {bug.get('location', '')} "
                        f"| {bug.get('description', '')} | {bug.get('cause', '')} "
                        f"| {bug.get('fix_suggestion', '')} |"
                    )
                lines.append("")

            lines.append("### 原始错误代码")
            lines.append("```python")
            lines.append(rec.get("original_code", ""))
            lines.append("```")
            lines.append("")

            lines.append("### 修复后代码")
            lines.append("```python")
            lines.append(rec.get("fixed_code", ""))
            lines.append("```")
            lines.append("")
            lines.append("---")
            lines.append("")

        return "\n".join(lines)
