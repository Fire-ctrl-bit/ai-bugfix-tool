/**
 * AI代码Bug自动检测与修复 - 前端交互逻辑
 */

// DOM 元素
const $ = (id) => document.getElementById(id);
const elements = {
    apiStatus: $("apiStatus"),
    statusDot: $("statusDot"),
    statusText: $("statusText"),
    sampleSelect: $("sampleSelect"),
    fileInput: $("fileInput"),
    clearBtn: $("clearBtn"),
    codeInput: $("codeInput"),
    codeName: $("codeName"),
    analyzeBtn: $("analyzeBtn"),
    analyzeBtnText: $("analyzeBtnText"),
    resultSection: $("resultSection"),
    emptyState: $("emptyState"),
    loadingBox: $("loadingBox"),
    errorBox: $("errorBox"),
    resultSummary: $("resultSummary"),
    bugList: $("bugList"),
    codeCompare: $("codeCompare"),
    historyBtn: $("historyBtn"),
    exportBtn: $("exportBtn"),
    historyModal: $("historyModal"),
    closeHistory: $("closeHistory"),
    historyList: $("historyList"),
};

// 初始化
document.addEventListener("DOMContentLoaded", () => {
    checkApiStatus();
    loadSamples();
    bindEvents();
});

// 绑定事件
function bindEvents() {
    elements.sampleSelect.addEventListener("change", onSampleChange);
    elements.fileInput.addEventListener("change", onFileUpload);
    elements.clearBtn.addEventListener("click", clearCode);
    elements.analyzeBtn.addEventListener("click", analyzeCode);
    elements.historyBtn.addEventListener("click", showHistory);
    elements.exportBtn.addEventListener("click", exportRecords);
    elements.closeHistory.addEventListener("click", () => {
        elements.historyModal.style.display = "none";
    });
    elements.historyModal.addEventListener("click", (e) => {
        if (e.target === elements.historyModal) {
            elements.historyModal.style.display = "none";
        }
    });
}

// 检查API Key状态
async function checkApiStatus() {
    try {
        const res = await fetch("/api/status");
        const data = await res.json();
        if (data.configured) {
            elements.statusDot.classList.add("configured");
            elements.statusText.textContent = "API已配置";
        } else {
            elements.statusText.textContent = "未配置API Key";
        }
    } catch {
        elements.statusText.textContent = "状态检查失败";
    }
}

// 加载示例列表
async function loadSamples() {
    try {
        const res = await fetch("/api/samples");
        const samples = await res.json();

        // 按类别分组
        const grouped = {};
        samples.forEach((s) => {
            if (!grouped[s.category]) grouped[s.category] = [];
            grouped[s.category].push(s);
        });

        Object.keys(grouped).forEach((category) => {
            const optgroup = document.createElement("optgroup");
            optgroup.label = category;
            grouped[category].forEach((s) => {
                const opt = document.createElement("option");
                opt.value = s.id;
                opt.textContent = s.name;
                optgroup.appendChild(opt);
            });
            elements.sampleSelect.appendChild(optgroup);
        });
    } catch {
        // 静默失败，用户可手动输入
    }
}

// 选择示例
async function onSampleChange() {
    const sampleId = elements.sampleSelect.value;
    if (!sampleId) return;

    try {
        const res = await fetch(`/api/samples/${sampleId}`);
        const data = await res.json();
        if (data.code) {
            elements.codeInput.value = data.code;
            elements.codeName.value = data.name;
        }
    } catch {
        showError("加载示例失败，请重试");
    }
}

// 文件上传
function onFileUpload(e) {
    const file = e.target.files[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = (event) => {
        elements.codeInput.value = event.target.result;
        elements.codeName.value = file.name.replace(/\.py$/, "");
    };
    reader.readAsText(file);
    e.target.value = ""; // 重置以允许重复上传同一文件
}

// 清空代码
function clearCode() {
    elements.codeInput.value = "";
    elements.codeName.value = "";
    elements.sampleSelect.value = "";
    elements.resultSection.style.display = "none";
    elements.emptyState.style.display = "flex";
}

// 分析代码
async function analyzeCode() {
    const code = elements.codeInput.value.trim();
    const codeName = elements.codeName.value.trim() || "未命名代码";

    if (!code) {
        showError("请输入待分析的Python代码");
        return;
    }

    // 显示加载状态
    elements.analyzeBtn.disabled = true;
    elements.analyzeBtnText.textContent = "分析中...";
    elements.emptyState.style.display = "none";
    elements.resultSection.style.display = "flex";
    elements.loadingBox.style.display = "flex";
    elements.errorBox.style.display = "none";
    elements.resultSummary.innerHTML = "";
    elements.bugList.innerHTML = "";
    elements.codeCompare.innerHTML = "";

    try {
        const res = await fetch("/api/analyze", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ code, code_name: codeName }),
        });
        const data = await res.json();

        elements.loadingBox.style.display = "none";

        if (!res.ok || data.error) {
            showError(data.error || "分析失败，请重试");
            return;
        }

        renderResult(data);
    } catch (err) {
        elements.loadingBox.style.display = "none";
        showError(`网络请求失败：${err.message}`);
    } finally {
        elements.analyzeBtn.disabled = false;
        elements.analyzeBtnText.textContent = "开始检测与修复";
    }
}

// 渲染结果
function renderResult(data) {
    // 概要
    const bugCount = data.bug_count || 0;
    const hasBugs = data.has_bugs;
    const badgeClass = hasBugs ? "" : "ok";
    const badgeText = hasBugs ? `发现 ${bugCount} 个Bug` : "未发现Bug";
    const summaryHtml = `
        <div class="bug-badge ${badgeClass}">${badgeText}</div>
        <p class="summary-text">${escapeHtml(data.summary || "")}</p>
    `;
    elements.resultSummary.innerHTML = summaryHtml;

    // Bug列表
    const bugs = data.bugs || [];
    if (bugs.length > 0) {
        elements.bugList.innerHTML = bugs
            .map(
                (bug, i) => `
            <div class="bug-card">
                <div class="bug-header">
                    <span class="bug-category">${escapeHtml(bug.category || "未知类型")}</span>
                    <span class="bug-location">${escapeHtml(bug.location || "")}</span>
                </div>
                <div class="bug-field"><span class="label">描述：</span><span class="value">${escapeHtml(bug.description || "")}</span></div>
                <div class="bug-field"><span class="label">原因：</span><span class="value">${escapeHtml(bug.cause || "")}</span></div>
                <div class="bug-field"><span class="label">修复：</span><span class="value">${escapeHtml(bug.fix_suggestion || "")}</span></div>
            </div>
        `
            )
            .join("");
    }

    // 代码对比
    elements.codeCompare.innerHTML = `
        <div class="code-block original">
            <div class="code-title">原始代码</div>
            <pre><code class="language-python">${escapeHtml(data.original_code || "")}</code></pre>
        </div>
        <div class="code-block fixed">
            <div class="code-title">修复后代码</div>
            <pre><code class="language-python">${escapeHtml(data.fixed_code || "")}</code></pre>
        </div>
    `;

    // 应用代码高亮
    document.querySelectorAll("pre code").forEach((block) => {
        hljs.highlightElement(block);
    });
}

// 显示错误
function showError(msg) {
    elements.errorBox.textContent = msg;
    elements.errorBox.style.display = "block";
}

// 显示历史记录
async function showHistory() {
    elements.historyModal.style.display = "flex";
    elements.historyList.innerHTML = '<p class="history-empty">加载中...</p>';

    try {
        const res = await fetch("/api/records");
        const records = await res.json();

        if (!records || records.length === 0) {
            elements.historyList.innerHTML =
                '<p class="history-empty">暂无历史记录</p>';
            return;
        }

        elements.historyList.innerHTML = records
            .slice()
            .reverse()
            .map(
                (r) => `
            <div class="history-item">
                <div class="hi-header">
                    <span class="hi-name">${escapeHtml(r.code_name || "未命名")}</span>
                    <span class="hi-time">${escapeHtml(r.analyzed_at || "")}</span>
                </div>
                <p class="hi-summary">${escapeHtml(r.summary || "无")}</p>
                <p class="hi-bugs">Bug数量：${r.bug_count || 0}</p>
            </div>
        `
            )
            .join("");
    } catch {
        elements.historyList.innerHTML =
            '<p class="history-empty">加载失败</p>';
    }
}

// 导出记录表
function exportRecords() {
    window.location.href = "/api/export";
}

// HTML转义防止XSS
function escapeHtml(text) {
    if (!text) return "";
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}
