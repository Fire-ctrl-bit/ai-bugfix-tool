"""
智谱AI API 调用封装
基于智谱AI开放平台 HTTP API，兼容 OpenAI 格式
"""
import requests
import json
import re
from config import ZHIPUAI_API_KEY, ZHIPUAI_BASE_URL, ZHIPUAI_MODEL


class ZhipuAIService:
    """智谱AI 服务封装"""

    def __init__(self, api_key=None, model=None):
        self.api_key = api_key or ZHIPUAI_API_KEY
        self.model = model or ZHIPUAI_MODEL
        self.base_url = ZHIPUAI_BASE_URL
        self.chat_url = f"{self.base_url}/chat/completions"

    def chat_completion(self, messages, temperature=0.3, max_tokens=4096):
        """
        调用智谱AI对话接口

        Args:
            messages: 消息列表 [{"role": "system/user/assistant", "content": "..."}]
            temperature: 温度参数，越低输出越稳定
            max_tokens: 最大生成token数

        Returns:
            str: AI回复的文本内容

        Raises:
            RuntimeError: API调用失败时抛出，包含错误码和详情
        """
        if not self.api_key or self.api_key == "your_api_key_here":
            raise RuntimeError(
                "未配置智谱AI API Key，请在 .env 文件中设置 ZHIPUAI_API_KEY"
            )

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        try:
            response = requests.post(
                self.chat_url, headers=headers, json=payload, timeout=60
            )
        except requests.exceptions.ConnectionError:
            raise RuntimeError("网络连接失败，请检查网络是否正常")
        except requests.exceptions.Timeout:
            raise RuntimeError("请求超时，请稍后重试")

        if response.status_code != 200:
            self._handle_error(response.status_code, response.text)

        result = response.json()
        return result["choices"][0]["message"]["content"]

    def chat_completion_json(self, messages, temperature=0.3, max_tokens=4096):
        """
        调用对话接口并解析JSON结果

        Returns:
            dict/str: 成功解析返回dict，解析失败返回原始文本
        """
        content = self.chat_completion(messages, temperature, max_tokens)
        return self._parse_json(content)

    @staticmethod
    def _parse_json(text):
        """从AI回复中提取并解析JSON，容忍三引号等非标准格式"""
        # 第1层：尝试直接解析
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # 第2层：提取 ```json ... ``` 代码块后解析
        if "```json" in text:
            start = text.index("```json") + 7
            end = text.index("```", start)
            block = text[start:end].strip()
            try:
                return json.loads(block)
            except json.JSONDecodeError:
                # 进入第3层容错
                return ZhipuAIService._repair_and_parse(block)

        # 第3层：提取 { ... } 最外层后尝试修复解析
        if "{" in text and "}" in text:
            start = text.index("{")
            end = text.rindex("}") + 1
            block = text[start:end]
            try:
                return json.loads(block)
            except json.JSONDecodeError:
                return ZhipuAIService._repair_and_parse(block)

        return text

    @staticmethod
    def _repair_and_parse(block):
        """
        修复AI返回的非标准JSON并解析
        主要处理：fixed_code字段用三引号\"\"\"包裹代码的情况
        """
        # 处理 fixed_code 用三引号包裹的情况
        # 匹配 "fixed_code": """ ... """ 的模式
        triple_quote_pattern = r'"fixed_code"\s*:\s*"""(.*?)"""'
        match = re.search(triple_quote_pattern, block, re.DOTALL)
        if match:
            code_content = match.group(1)
            # 将代码转为合法JSON字符串：转义引号、换行、反斜杠
            escaped = code_content.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\r', '\\r').replace('\t', '\\t')
            block = block[:match.start()] + '"fixed_code": "' + escaped + '"' + block[match.end():]

        # 同样处理 original_code 字段（如果存在三引号）
        match2 = re.search(triple_quote_pattern.replace('fixed_code', 'original_code'), block, re.DOTALL)
        if match2:
            code_content = match2.group(1)
            escaped = code_content.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\r', '\\r').replace('\t', '\\t')
            block = block[:match2.start()] + '"original_code": "' + escaped + '"' + block[match2.end():]

        try:
            return json.loads(block)
        except json.JSONDecodeError as e:
            # 最后兜底：尝试用正则提取关键字段
            return ZhipuAIService._regex_extract(block, str(e))

    @staticmethod
    def _regex_extract(block, error_msg):
        """最终兜底：用正则从非标准JSON中提取关键字段"""
        def find_str(field):
            m = re.search(rf'"{field}"\s*:\s*"((?:[^"\\]|\\.)*)"', block, re.DOTALL)
            return m.group(1) if m else ""

        def find_bool(field):
            m = re.search(rf'"{field}"\s*:\s*(true|false)', block)
            return m.group(1) == "true" if m else True

        def find_int(field):
            m = re.search(rf'"{field}"\s*:\s*(\d+)', block)
            return int(m.group(1)) if m else 0

        # 提取fixed_code：优先标准字符串，其次三引号
        fixed = find_str("fixed_code")
        if not fixed:
            m = re.search(r'"fixed_code"\s*:\s*"""(.*?)"""', block, re.DOTALL)
            fixed = m.group(1) if m else ""

        return {
            "has_bugs": find_bool("has_bugs"),
            "bug_count": find_int("bug_count"),
            "bugs": [],
            "fixed_code": fixed,
            "summary": find_str("summary") or f"JSON解析失败({error_msg[:80]})，已用兜底方式提取",
        }

    @staticmethod
    def _handle_error(status_code, response_text):
        """处理API错误"""
        error_map = {
            401: "API Key无效或未授权，请检查 .env 中的 ZHIPUAI_API_KEY",
            429: "请求过于频繁，请稍后重试",
            500: "智谱AI服务器内部错误，请稍后重试",
            503: "服务暂时不可用，请稍后重试",
        }
        msg = error_map.get(
            status_code, f"API调用失败，错误码: {status_code}"
        )
        raise RuntimeError(f"{msg}（详情: {response_text[:200]}）")
