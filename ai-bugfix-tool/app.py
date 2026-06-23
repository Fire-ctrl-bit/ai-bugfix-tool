"""
AI代码Bug自动检测与修复 - Flask主应用
"""
import os
import json
from flask import Flask, render_template, request, jsonify, send_file, Response
from config import SECRET_KEY, SAMPLES_DIR, check_api_key
from services.bugfix_service import BugfixService

app = Flask(__name__)
app.secret_key = SECRET_KEY


@app.route("/")
def index():
    """主页面"""
    return render_template("index.html")


@app.route("/api/status")
def api_status():
    """检查API Key配置状态"""
    return jsonify({"configured": check_api_key()})


@app.route("/api/analyze", methods=["POST"])
def analyze():
    """提交代码进行Bug分析与修复"""
    if not check_api_key():
        return jsonify({"error": "未配置API Key，请在 .env 文件中设置 ZHIPUAI_API_KEY"}), 400

    data = request.get_json()
    if not data or "code" not in data:
        return jsonify({"error": "请提供待分析的代码"}), 400

    code = data["code"].strip()
    if not code:
        return jsonify({"error": "代码不能为空"}), 400

    code_name = data.get("code_name", "未命名代码")

    try:
        service = BugfixService()
        result = service.analyze_and_fix(code, code_name)
        return jsonify(result)
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 500
    except Exception as e:
        return jsonify({"error": f"分析过程中发生未知错误：{str(e)}"}), 500


@app.route("/api/samples")
def get_samples():
    """获取示例代码列表"""
    samples = []
    categories = {
        "basic": "基础型 - 语法错误",
        "intermediate": "进阶型 - 逻辑错误",
        "comprehensive": "综合型 - 多Bug",
    }
    for cat_id, cat_name in categories.items():
        cat_dir = os.path.join(SAMPLES_DIR, cat_id)
        if not os.path.isdir(cat_dir):
            continue
        for fname in sorted(os.listdir(cat_dir)):
            if fname.endswith(".py"):
                samples.append({
                    "id": f"{cat_id}/{fname}",
                    "name": fname[:-3],
                    "category": cat_name,
                })
    return jsonify(samples)


@app.route("/api/samples/<path:sample_id>")
def get_sample_code(sample_id):
    """获取指定示例的代码内容"""
    filepath = os.path.join(SAMPLES_DIR, sample_id)
    if not os.path.isfile(filepath) or not filepath.endswith(".py"):
        return jsonify({"error": "示例不存在"}), 404
    with open(filepath, "r", encoding="utf-8") as f:
        code = f.read()
    return jsonify({"code": code, "name": os.path.basename(sample_id)[:-3]})


@app.route("/api/records")
def get_records():
    """获取历史分析记录"""
    return jsonify(BugfixService.get_records())


@app.route("/api/export")
def export_records():
    """导出错误分析记录表为Markdown文件"""
    markdown = BugfixService.export_markdown()
    return Response(
        markdown,
        mimetype="text/markdown",
        headers={"Content-Disposition": "attachment; filename=bugfix-records.md"},
    )


if __name__ == "__main__":
    port = int(os.getenv("FLASK_PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "True").lower() == "true"
    print(f"\n{'='*50}")
    print("  AI代码Bug自动检测与修复系统")
    print(f"{'='*50}")
    print(f"  访问地址: http://localhost:{port}")
    print(f"  API状态: {'已配置' if check_api_key() else '未配置API Key'}")
    print(f"{'='*50}\n")
    app.run(host="0.0.0.0", port=port, debug=debug)
