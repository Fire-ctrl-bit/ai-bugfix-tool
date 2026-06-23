# AGENTS.md - ai-bugfix-tool 工作手册

## 项目概述

基于智谱AI(GLM)的Python代码Bug自动检测与修复Web应用。大学课程设计实训项目。

## 技术栈

- 后端：Flask + requests + python-dotenv
- 前端：原生 HTML/CSS/JS + highlight.js (CDN)
- AI：智谱AI glm-4-flash（免费模型，兼容OpenAI格式）

## 启动

```bash
pip install -r requirements.txt
# 配置 .env 中的 ZHIPUAI_API_KEY
python app.py  # → http://localhost:5000
```

## 关键约定

- API Key 只从 `.env` / 环境变量读取，不硬编码
- AI 返回结果必须为 JSON，`ai_service.py` 的 `_parse_json` 有三层容错（标准解析→三引号修复→正则兜底）
- `fixed_code` 字段必须是完整可运行的 Python 代码
- 分析记录自动存入 `data/records.json`，可通过 `/api/export` 导出 Markdown
- 示例代码分三级：`samples/basic`(语法)、`samples/intermediate`(逻辑)、`samples/comprehensive`(多Bug)

## API 路由

| 方法 | 路径 | 功能 |
|------|------|------|
| GET | / | 主页面 |
| GET | /api/status | API Key配置状态 |
| POST | /api/analyze | 提交代码分析 |
| GET | /api/samples | 示例列表 |
| GET | /api/samples/<id> | 获取示例代码 |
| GET | /api/records | 历史记录 |
| GET | /api/export | 导出Markdown记录表 |

## 测试

```bash
python test_all_samples.py  # 批量测试8个示例
```
