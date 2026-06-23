# AI代码Bug自动检测与修复系统

基于智谱AI(GLM)大模型的Python代码Bug自动检测、定位、分析与一键修复系统。

## 功能特性

- **Bug自动检测**：支持语法错误、逻辑错误、运行异常、多Bug综合检测
- **精准定位**：AI自动定位Bug所在行号，分析错误原因
- **一键修复**：自动生成修复后的完整代码，保留原有风格
- **代码对比**：原始代码与修复代码并排展示，直观可见差异
- **错误分析记录表**：自动记录每次分析结果，支持导出为Markdown格式
- **示例代码库**：内置8个带Bug的Python示例，覆盖三个难度等级

## 快速开始

### 1. 安装依赖

```bash
cd ai-bugfix-tool
pip install -r requirements.txt
```

### 2. 配置API Key

复制 `.env.example` 为 `.env`，填入你的智谱AI API Key：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```
ZHIPUAI_API_KEY=你的API Key
ZHIPUAI_MODEL=glm-4-flash
```

API Key 获取地址：https://bigmodel.cn/usercenter/proj-mgmt/apikeys

### 3. 启动应用

```bash
python app.py
```

浏览器打开 http://localhost:5000 即可使用。

## 使用方法

1. **输入代码**：在左侧编辑器粘贴Python代码，或从顶部下拉框选择示例代码，或上传.py文件
2. **开始分析**：点击"开始检测与修复"按钮，等待AI分析
3. **查看结果**：右侧展示Bug详情、错误原因、修复建议和修复后代码
4. **导出记录**：点击"导出记录表"下载错误分析记录表（Markdown格式）

## 批量测试

启动应用后，运行测试脚本可逐一验证所有8个示例的Bug检测修复流程：

```bash
python test_all_samples.py
```

该脚本会依次调用每个示例代码的AI分析接口，输出Bug数量、修复结果和通过/失败状态。

## 示例代码库

| 难度 | 文件 | Bug类型 |
|------|------|---------|
| 基础型 | 01_indentation.py | 缩进错误 |
| 基础型 | 02_missing_colon.py | 冒号缺失 |
| 基础型 | 03_bracket_mismatch.py | 括号不匹配 |
| 进阶型 | 01_off_by_one.py | 差一错误 |
| 进阶型 | 02_wrong_operator.py | 运算符错误 |
| 进阶型 | 03_infinite_loop.py | 死循环 |
| 综合型 | 01_student_grade.py | 多Bug（语法+逻辑） |
| 综合型 | 02_file_processor.py | 多Bug（语法+异常+逻辑） |

## 技术栈

- 后端：Flask
- 前端：HTML + CSS + JavaScript
- AI模型：智谱AI GLM-4-Flash
- 代码高亮：highlight.js

## 项目结构

```
ai-bugfix-tool/
├── app.py                # Flask主应用
├── config.py             # 配置管理
├── requirements.txt      # Python依赖
├── .env.example          # 环境变量模板（复制为.env填入API Key）
├── .env                  # 实际配置文件（不入版本控制）
├── test_all_samples.py   # 批量测试脚本（测试所有8个示例）
├── services/
│   ├── ai_service.py     # 智谱AI调用封装（含JSON解析容错）
│   └── bugfix_service.py # Bug检测修复业务逻辑
├── samples/              # 带Bug示例代码库
│   ├── basic/            # 基础型（语法错误）
│   ├── intermediate/     # 进阶型（逻辑错误）
│   └── comprehensive/    # 综合型（多Bug）
├── templates/
│   └── index.html        # Web界面
├── static/
│   ├── css/style.css     # 样式
│   └── js/app.js         # 前端逻辑
└── data/
    └── records.json      # 分析记录（自动生成）
```
