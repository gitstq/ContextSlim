<p align="center">
  <a href="#简体中文">简体中文</a> &nbsp;|&nbsp;
  <a href="#繁體中文">繁體中文</a> &nbsp;|&nbsp;
  <a href="#english">English</a>
</p>

---

<h1 id="简体中文">🧠 ContextSlim</h1>

<p align="center">
  <strong>轻量级 AI 上下文智能瘦身引擎</strong><br>
  多策略压缩 AI 对话上下文，显著减少 Token 用量，让每一轮对话都物尽其用。
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-v1.0.0-blue" alt="Version">
  <img src="https://img.shields.io/badge/python-%3E%3D3.8-green" alt="Python">
  <img src="https://img.shields.io/badge/license-MIT-orange" alt="License">
  <img src="https://img.shields.io/badge/dependencies-zero-brightgreen" alt="Zero Dependencies">
</p>

---

## 📖 项目介绍

**ContextSlim** 是一款专为 AI 对话场景设计的上下文压缩工具。在长对话中，上下文窗口往往是最昂贵的资源——冗余消息、重复内容、过长的代码块和 JSON 数据会迅速吞噬可用 Token。ContextSlim 通过多策略智能压缩，在不丢失关键信息的前提下，大幅缩减上下文体积，帮助开发者**节省 Token 开销、提升对话质量、延长有效对话轮次**。

### ✨ 核心特性

| 特性 | 说明 |
|------|------|
| 🗜️ **智能上下文压缩** | 多策略压缩 AI 对话上下文，减少 Token 用量 |
| 📦 **JSON 智能压缩** | 移除 null 值、截断长字符串、折叠大数组 |
| 💻 **代码智能压缩** | 去除注释、空行、截断过长代码块 |
| 📝 **文本智能压缩** | 空白优化、去重、关键句提取 |
| 🔍 **消息去重** | 基于签名的近重复消息检测与移除 |
| ⭐ **重要性评分** | 基于角色、位置、内容模式的消息重要性评分 |
| 🎚️ **三级压缩** | Light / Balanced / Aggressive 三种压缩强度 |
| 🖥️ **CLI 工具** | 命令行接口，支持文件和管道输入 |
| 📊 **上下文分析** | 不压缩，直接分析内容类型和 Token 分布 |

### 🆚 为什么选择 ContextSlim？

灵感来源于 GitHub Trending 热门项目 [Headroom](https://github.com/headroom-app/headroom)（AI Agent 上下文压缩层），ContextSlim 是一次**独立自研实现**，走出了不同的技术路线：

| 对比维度 | ContextSlim | Headroom |
|----------|-------------|----------|
| 外部依赖 | **零依赖** | 依赖 HuggingFace 模型 |
| 核心方法 | **规则引擎 + 统计方法** | 基于 ML 模型推理 |
| 资源占用 | **极低**，适合资源受限环境 | 需要 GPU / 大内存 |
| 跨平台 | **纯 Python**，开箱即用 | 依赖深度学习框架 |
| 部署难度 | **pip install 即用** | 需配置模型环境 |

> 💡 **一句话总结**：ContextSlim 用最轻量的方式解决上下文膨胀问题——无需模型、无需 GPU、一个 `pip install` 搞定。

---

## 🚀 快速开始

### 安装

```bash
pip install contextslim
```

### 30 秒上手

```python
from contextslim import ContextSlim, CompressionLevel

slim = ContextSlim()
result = slim.compress(messages, level=CompressionLevel.BALANCED)
print(result.summary())
```

### CLI 快速体验

```bash
# 运行内置演示
contextslim demo

# 压缩 JSON 文件
contextslim compress input.json --level balanced

# 分析上下文构成
contextslim analyze input.json

# 查看版本信息
contextslim version
```

---

## 📚 详细使用指南

### Python API

#### 基本使用

```python
from contextslim import ContextSlim

slim = ContextSlim()
result = slim.compress([
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Hello!"},
    {"role": "assistant", "content": "Hi there! How can I help you?"},
])

# 查看压缩结果
print(f"原始 Token: {result.original_tokens}")
print(f"压缩 Token: {result.compressed_tokens}")
print(f"压缩率: {result.compression_ratio:.1%}")
```

#### 自定义配置

```python
from contextslim import ContextSlim, ContextSlimConfig, CompressionLevel

config = ContextSlimConfig(
    level=CompressionLevel.AGGRESSIVE,       # 激进压缩
    preserve_system_messages=True,            # 保留系统消息
    preserve_last_n_messages=3,               # 保留最后 3 条消息
    max_context_tokens=4096,                  # 最大上下文 Token 数
    enable_dedup=True,                        # 启用消息去重
    enable_truncation=True,                   # 启用截断
    enable_json_compact=True,                 # 启用 JSON 压缩
    enable_code_strip=True,                   # 启用代码压缩
    enable_importance_scoring=True,           # 启用重要性评分
)
slim = ContextSlim(config)
result = slim.compress(messages)
```

#### 上下文分析

```python
from contextslim import ContextSlim

slim = ContextSlim()
analysis = slim.analyze(messages)

# analysis 包含：
# - 总 Token 数
# - 各角色消息占比
# - 内容类型分布（文本 / 代码 / JSON）
# - 消息长度分布
```

#### 压缩原始文本

```python
from contextslim import ContextSlim

slim = ContextSlim()
result = slim.compress_raw(long_text)
print(result.compressed_content)
```

#### JSON 输出

```python
from contextslim import ContextSlim

slim = ContextSlim()
result = slim.compress(messages)
json_output = result.to_json()  # 获取结构化 JSON 输出
```

### CLI 完整命令

```bash
# 压缩文件（支持 JSON 格式的消息列表）
contextslim compress input.json --level balanced --output result.json

# 指定压缩级别：light / balanced / aggressive
contextslim compress input.json --level aggressive

# 分析上下文
contextslim analyze input.json

# 管道输入
cat messages.json | contextslim compress --level light

# 运行演示
contextslim demo

# 查看版本
contextslim version
```

### 配置选项一览

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `level` | `CompressionLevel` | `balanced` | 压缩级别：`light` / `balanced` / `aggressive` |
| `max_context_tokens` | `int` | `4096` | 最大上下文 Token 数 |
| `preserve_system_messages` | `bool` | `True` | 是否保留系统消息 |
| `preserve_last_n_messages` | `int` | `2` | 保留最后 N 条消息不被压缩 |
| `enable_dedup` | `bool` | `True` | 启用消息去重 |
| `enable_truncation` | `bool` | `True` | 启用长消息截断 |
| `enable_json_compact` | `bool` | `True` | 启用 JSON 内容压缩 |
| `enable_code_strip` | `bool` | `True` | 启用代码块压缩 |
| `enable_importance_scoring` | `bool` | `True` | 启用重要性评分 |

### 三级压缩策略说明

| 级别 | 策略 | 适用场景 |
|------|------|----------|
| 🟢 **Light** | 仅去重 + 基础空白压缩 | 对话较短、上下文充裕 |
| 🟡 **Balanced** | 去重 + 截断 + JSON/代码压缩 + 重要性评分 | **大多数场景的推荐选择** |
| 🔴 **Aggressive** | 全策略启用 + 激进截断 + 深度压缩 | 上下文严重不足、长对话场景 |

---

## 🏗️ 项目结构

```
contextslim/
├── src/contextslim/
│   ├── __init__.py              # 📦 包入口，导出核心 API
│   ├── engine.py                # 🧠 核心压缩引擎
│   ├── models.py                # 📋 数据模型（Message、CompressionResult 等）
│   ├── config.py                # ⚙️ 配置管理（CompressionLevel、ContextSlimConfig）
│   ├── cli.py                   # 🖥️ CLI 入口
│   ├── compressors/
│   │   ├── base.py              # 🔧 压缩器基类
│   │   ├── json_compactor.py    # 📦 JSON 压缩器
│   │   ├── code_compactor.py    # 💻 代码压缩器
│   │   ├── text_compactor.py    # 📝 文本压缩器
│   │   ├── deduplicator.py      # 🔍 消息去重器
│   │   └── importance_scorer.py # ⭐ 重要性评分器
│   └── utils/
│       └── helpers.py           # 🛠️ 工具函数
├── tests/
│   └── test_contextslim.py      # 🧪 测试用例
├── pyproject.toml               # 📦 项目配置
├── LICENSE                      # 📄 MIT 开源协议
└── CONTRIBUTING.md              # 🤝 贡献指南
```

---

## 💡 设计思路与迭代规划

### 设计理念

ContextSlim 的核心设计哲学是**「够用就好」**：

1. **零依赖原则** — 不引入任何外部库，确保在任何 Python 环境中都能直接运行
2. **规则优先** — 用确定性规则替代概率模型，压缩结果可预测、可复现
3. **渐进式压缩** — 三级策略让用户在「信息保留」与「Token 节省」之间自由权衡
4. **模块化架构** — 每个压缩器独立运作，可单独启用或禁用，便于扩展

### 路线图

- [x] **v1.0.0** — 核心压缩引擎、CLI 工具、基础压缩器
- [ ] **v1.1.0** — 支持流式消息压缩、自定义压缩器插件
- [ ] **v1.2.0** — 对话轮次感知压缩、语义相似度去重
- [ ] **v2.0.0** — 可选 ML 加速后端、多语言文本优化

---

## 📦 打包与部署指南

### 从源码安装

```bash
git clone https://github.com/gitstq/ContextSlim.git
cd ContextSlim
pip install -e .
```

### 构建发布包

```bash
# 安装构建工具
pip install build

# 构建 sdist 和 wheel
python -m build

# 生成的包在 dist/ 目录下
ls dist/
# contextslim-1.0.0.tar.gz
# contextslim-1.0.0-py3-none-any.whl
```

### 发布到 PyPI

```bash
# 安装 twine
pip install twine

# 上传（建议先测试环境验证）
twine upload dist/*
```

### Docker 部署（可选）

```dockerfile
FROM python:3.8-slim
WORKDIR /app
COPY . .
RUN pip install -e .
ENTRYPOINT ["contextslim"]
```

```bash
docker build -t contextslim .
docker run contextslim version
```

---

## 🤝 贡献指南

我们欢迎并感谢每一位贡献者！无论是修复 Bug、新增功能，还是改进文档，你的参与都让 ContextSlim 变得更好。

### 贡献流程

1. **Fork** 本仓库
2. 创建特性分支：`git checkout -b feature/your-feature`
3. 提交更改：`git commit -m "feat: add your feature"`
4. 推送分支：`git push origin feature/your-feature`
5. 提交 **Pull Request**

### 开发环境

```bash
git clone https://github.com/gitstq/ContextSlim.git
cd ContextSlim
pip install -e ".[dev]"
pytest
```

### 代码规范

- 遵循 **PEP 8** 编码规范
- 所有公共 API 必须包含 **docstring**
- 新功能需附带对应的**单元测试**
- Commit message 遵循 [Conventional Commits](https://www.conventionalcommits.org/) 规范

详细的贡献指南请参阅 [CONTRIBUTING.md](CONTRIBUTING.md)。

---

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

```
MIT License

Copyright (c) 2024 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>

---
---

<h1 id="繁體中文">🧠 ContextSlim</h1>

<p align="center">
  <strong>輕量級 AI 上下文智慧瘦身引擎</strong><br>
  多策略壓縮 AI 對話上下文，顯著減少 Token 用量，讓每一輪對話都物盡其用。
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-v1.0.0-blue" alt="Version">
  <img src="https://img.shields.io/badge/python-%3E%3D3.8-green" alt="Python">
  <img src="https://img.shields.io/badge/license-MIT-orange" alt="License">
  <img src="https://img.shields.io/badge/dependencies-zero-brightgreen" alt="Zero Dependencies">
</p>

---

## 📖 專案介紹

**ContextSlim** 是一款專為 AI 對話場景設計的上下文壓縮工具。在長對話中，上下文視窗往往是最昂貴的資源——冗餘訊息、重複內容、過長的程式碼區塊和 JSON 資料會迅速吞噬可用 Token。ContextSlim 透過多策略智慧壓縮，在不遺失關鍵資訊的前提下，大幅縮減上下文體積，協助開發者**節省 Token 開銷、提升對話品質、延長有效對話輪次**。

### ✨ 核心特性

| 特性 | 說明 |
|------|------|
| 🗜️ **智慧上下文壓縮** | 多策略壓縮 AI 對話上下文，減少 Token 用量 |
| 📦 **JSON 智慧壓縮** | 移除 null 值、截斷長字串、摺疊大陣列 |
| 💻 **程式碼智慧壓縮** | 去除註解、空行、截斷過長程式碼區塊 |
| 📝 **文字智慧壓縮** | 空白最佳化、去重、關鍵句提取 |
| 🔍 **訊息去重** | 基於簽章的近重複訊息偵測與移除 |
| ⭐ **重要性評分** | 基於角色、位置、內容模式的訊息重要性評分 |
| 🎚️ **三級壓縮** | Light / Balanced / Aggressive 三種壓縮強度 |
| 🖥️ **CLI 工具** | 命令列介面，支援檔案和管道輸入 |
| 📊 **上下文分析** | 不壓縮，直接分析內容類型和 Token 分佈 |

### 🆚 為什麼選擇 ContextSlim？

靈感來源於 GitHub Trending 熱門專案 [Headroom](https://github.com/headroom-app/headroom)（AI Agent 上下文壓縮層），ContextSlim 是一次**獨立自研實作**，走出了不同的技術路線：

| 對比維度 | ContextSlim | Headroom |
|----------|-------------|----------|
| 外部依賴 | **零依賴** | 依賴 HuggingFace 模型 |
| 核心方法 | **規則引擎 + 統計方法** | 基於 ML 模型推論 |
| 資源佔用 | **極低**，適合資源受限環境 | 需要 GPU / 大記憶體 |
| 跨平台 | **純 Python**，開箱即用 | 依賴深度學習框架 |
| 部署難度 | **pip install 即用** | 需配置模型環境 |

> 💡 **一句話總結**：ContextSlim 用最輕量的方式解決上下文膨脹問題——無需模型、無需 GPU、一個 `pip install` 搞定。

---

## 🚀 快速開始

### 安裝

```bash
pip install contextslim
```

### 30 秒上手

```python
from contextslim import ContextSlim, CompressionLevel

slim = ContextSlim()
result = slim.compress(messages, level=CompressionLevel.BALANCED)
print(result.summary())
```

### CLI 快速體驗

```bash
# 執行內建演示
contextslim demo

# 壓縮 JSON 檔案
contextslim compress input.json --level balanced

# 分析上下文構成
contextslim analyze input.json

# 查看版本資訊
contextslim version
```

---

## 📚 詳細使用指南

### Python API

#### 基本使用

```python
from contextslim import ContextSlim

slim = ContextSlim()
result = slim.compress([
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Hello!"},
    {"role": "assistant", "content": "Hi there! How can I help you?"},
])

# 查看壓縮結果
print(f"原始 Token: {result.original_tokens}")
print(f"壓縮 Token: {result.compressed_tokens}")
print(f"壓縮率: {result.compression_ratio:.1%}")
```

#### 自訂配置

```python
from contextslim import ContextSlim, ContextSlimConfig, CompressionLevel

config = ContextSlimConfig(
    level=CompressionLevel.AGGRESSIVE,       # 激進壓縮
    preserve_system_messages=True,            # 保留系統訊息
    preserve_last_n_messages=3,               # 保留最後 3 則訊息
    max_context_tokens=4096,                  # 最大上下文 Token 數
    enable_dedup=True,                        # 啟用訊息去重
    enable_truncation=True,                   # 啟用截斷
    enable_json_compact=True,                 # 啟用 JSON 壓縮
    enable_code_strip=True,                   # 啟用程式碼壓縮
    enable_importance_scoring=True,           # 啟用重要性評分
)
slim = ContextSlim(config)
result = slim.compress(messages)
```

#### 上下文分析

```python
from contextslim import ContextSlim

slim = ContextSlim()
analysis = slim.analyze(messages)

# analysis 包含：
# - 總 Token 數
# - 各角色訊息佔比
# - 內容類型分佈（文字 / 程式碼 / JSON）
# - 訊息長度分佈
```

#### 壓縮原始文字

```python
from contextslim import ContextSlim

slim = ContextSlim()
result = slim.compress_raw(long_text)
print(result.compressed_content)
```

#### JSON 輸出

```python
from contextslim import ContextSlim

slim = ContextSlim()
result = slim.compress(messages)
json_output = result.to_json()  # 取得結構化 JSON 輸出
```

### CLI 完整命令

```bash
# 壓縮檔案（支援 JSON 格式的訊息列表）
contextslim compress input.json --level balanced --output result.json

# 指定壓縮級別：light / balanced / aggressive
contextslim compress input.json --level aggressive

# 分析上下文
contextslim analyze input.json

# 管道輸入
cat messages.json | contextslim compress --level light

# 執行演示
contextslim demo

# 查看版本
contextslim version
```

### 配置選項一覽

| 參數 | 類型 | 預設值 | 說明 |
|------|------|--------|------|
| `level` | `CompressionLevel` | `balanced` | 壓縮級別：`light` / `balanced` / `aggressive` |
| `max_context_tokens` | `int` | `4096` | 最大上下文 Token 數 |
| `preserve_system_messages` | `bool` | `True` | 是否保留系統訊息 |
| `preserve_last_n_messages` | `int` | `2` | 保留最後 N 則訊息不被壓縮 |
| `enable_dedup` | `bool` | `True` | 啟用訊息去重 |
| `enable_truncation` | `bool` | `True` | 啟用長訊息截斷 |
| `enable_json_compact` | `bool` | `True` | 啟用 JSON 內容壓縮 |
| `enable_code_strip` | `bool` | `True` | 啟用程式碼區塊壓縮 |
| `enable_importance_scoring` | `bool` | `True` | 啟用重要性評分 |

### 三級壓縮策略說明

| 級別 | 策略 | 適用場景 |
|------|------|----------|
| 🟢 **Light** | 僅去重 + 基礎空白壓縮 | 對話較短、上下文充裕 |
| 🟡 **Balanced** | 去重 + 截斷 + JSON/程式碼壓縮 + 重要性評分 | **大多數場景的推薦選擇** |
| 🔴 **Aggressive** | 全策略啟用 + 激進截斷 + 深度壓縮 | 上下文嚴重不足、長對話場景 |

---

## 🏗️ 專案結構

```
contextslim/
├── src/contextslim/
│   ├── __init__.py              # 📦 套件入口，匯出核心 API
│   ├── engine.py                # 🧠 核心壓縮引擎
│   ├── models.py                # 📋 資料模型（Message、CompressionResult 等）
│   ├── config.py                # ⚙️ 配置管理（CompressionLevel、ContextSlimConfig）
│   ├── cli.py                   # 🖥️ CLI 入口
│   ├── compressors/
│   │   ├── base.py              # 🔧 壓縮器基類
│   │   ├── json_compactor.py    # 📦 JSON 壓縮器
│   │   ├── code_compactor.py    # 💻 程式碼壓縮器
│   │   ├── text_compactor.py    # 📝 文字壓縮器
│   │   ├── deduplicator.py      # 🔍 訊息去重器
│   │   └── importance_scorer.py # ⭐ 重要性評分器
│   └── utils/
│       └── helpers.py           # 🛠️ 工具函式
├── tests/
│   └── test_contextslim.py      # 🧪 測試用例
├── pyproject.toml               # 📦 專案配置
├── LICENSE                      # 📄 MIT 開源協議
└── CONTRIBUTING.md              # 🤝 貢獻指南
```

---

## 💡 設計思路與迭代規劃

### 設計理念

ContextSlim 的核心設計哲學是**「夠用就好」**：

1. **零依賴原則** — 不引入任何外部函式庫，確保在任何 Python 環境中都能直接執行
2. **規則優先** — 用確定性規則取代機率模型，壓縮結果可預測、可重現
3. **漸進式壓縮** — 三級策略讓使用者在「資訊保留」與「Token 節省」之間自由權衡
4. **模組化架構** — 每個壓縮器獨立運作，可單獨啟用或停用，便於擴充

### 路線圖

- [x] **v1.0.0** — 核心壓縮引擎、CLI 工具、基礎壓縮器
- [ ] **v1.1.0** — 支援串流訊息壓縮、自訂壓縮器外掛
- [ ] **v1.2.0** — 對話輪次感知壓縮、語意相似度去重
- [ ] **v2.0.0** — 可選 ML 加速後端、多語言文字最佳化

---

## 📦 打包與部署指南

### 從原始碼安裝

```bash
git clone https://github.com/gitstq/ContextSlim.git
cd ContextSlim
pip install -e .
```

### 建構發布包

```bash
# 安裝建構工具
pip install build

# 建構 sdist 和 wheel
python -m build

# 生成的套件在 dist/ 目錄下
ls dist/
# contextslim-1.0.0.tar.gz
# contextslim-1.0.0-py3-none-any.whl
```

### 發布到 PyPI

```bash
# 安裝 twine
pip install twine

# 上傳（建議先在測試環境驗證）
twine upload dist/*
```

### Docker 部署（可選）

```dockerfile
FROM python:3.8-slim
WORKDIR /app
COPY . .
RUN pip install -e .
ENTRYPOINT ["contextslim"]
```

```bash
docker build -t contextslim .
docker run contextslim version
```

---

## 🤝 貢獻指南

我們歡迎並感謝每一位貢獻者！無論是修復 Bug、新增功能，還是改進文件，你的參與都讓 ContextSlim 變得更好。

### 貢獻流程

1. **Fork** 本倉庫
2. 建立特性分支：`git checkout -b feature/your-feature`
3. 提交變更：`git commit -m "feat: add your feature"`
4. 推送分支：`git push origin feature/your-feature`
5. 提交 **Pull Request**

### 開發環境

```bash
git clone https://github.com/gitstq/ContextSlim.git
cd ContextSlim
pip install -e ".[dev]"
pytest
```

### 程式碼規範

- 遵循 **PEP 8** 編碼規範
- 所有公開 API 必須包含 **docstring**
- 新功能需附帶對應的**單元測試**
- Commit message 遵循 [Conventional Commits](https://www.conventionalcommits.org/) 規範

詳細的貢獻指南請參閱 [CONTRIBUTING.md](CONTRIBUTING.md)。

---

## 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

```
MIT License

Copyright (c) 2024 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>

---
---

<h1 id="english">🧠 ContextSlim</h1>

<p align="center">
  <strong>Lightweight AI Context Intelligent Slimming Engine</strong><br>
  Multi-strategy compression for AI conversation contexts — significantly reduce token usage and make every conversation turn count.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-v1.0.0-blue" alt="Version">
  <img src="https://img.shields.io/badge/python-%3E%3D3.8-green" alt="Python">
  <img src="https://img.shields.io/badge/license-MIT-orange" alt="License">
  <img src="https://img.shields.io/badge/dependencies-zero-brightgreen" alt="Zero Dependencies">
</p>

---

## 📖 About

**ContextSlim** is a context compression tool purpose-built for AI conversation scenarios. In long conversations, the context window is often the most expensive resource — redundant messages, duplicated content, oversized code blocks, and JSON data can quickly consume available tokens. ContextSlim applies multi-strategy intelligent compression to dramatically reduce context size **without losing critical information**, helping developers **save token costs, improve conversation quality, and extend effective conversation turns**.

### ✨ Core Features

| Feature | Description |
|---------|-------------|
| 🗜️ **Smart Context Compression** | Multi-strategy compression for AI conversation contexts to reduce token usage |
| 📦 **JSON Smart Compression** | Remove null values, truncate long strings, collapse large arrays |
| 💻 **Code Smart Compression** | Strip comments, blank lines, and truncate oversized code blocks |
| 📝 **Text Smart Compression** | Whitespace optimization, deduplication, key sentence extraction |
| 🔍 **Message Deduplication** | Signature-based near-duplicate message detection and removal |
| ⭐ **Importance Scoring** | Role-, position-, and content-pattern-based message importance scoring |
| 🎚️ **Three-Level Compression** | Light / Balanced / Aggressive compression intensities |
| 🖥️ **CLI Tool** | Command-line interface with file and pipe input support |
| 📊 **Context Analysis** | Analyze content types and token distribution without compression |

### 🆚 Why ContextSlim?

Inspired by the GitHub Trending project [Headroom](https://github.com/headroom-app/headroom) (an AI Agent context compression layer), ContextSlim is an **independently developed implementation** that takes a fundamentally different technical approach:

| Dimension | ContextSlim | Headroom |
|-----------|-------------|----------|
| External Dependencies | **Zero** | Depends on HuggingFace models |
| Core Approach | **Rule engine + statistical methods** | ML model inference |
| Resource Usage | **Minimal**, suited for resource-constrained environments | Requires GPU / large memory |
| Cross-Platform | **Pure Python**, works out of the box | Depends on deep learning frameworks |
| Deployment | **pip install and go** | Requires model environment setup |

> 💡 **In a nutshell**: ContextSlim solves context bloat the lightweight way — no models, no GPU, just one `pip install`.

---

## 🚀 Quick Start

### Installation

```bash
pip install contextslim
```

### 30-Second Demo

```python
from contextslim import ContextSlim, CompressionLevel

slim = ContextSlim()
result = slim.compress(messages, level=CompressionLevel.BALANCED)
print(result.summary())
```

### CLI Quick Tour

```bash
# Run the built-in demo
contextslim demo

# Compress a JSON file
contextslim compress input.json --level balanced

# Analyze context composition
contextslim analyze input.json

# Check version
contextslim version
```

---

## 📚 Detailed Usage Guide

### Python API

#### Basic Usage

```python
from contextslim import ContextSlim

slim = ContextSlim()
result = slim.compress([
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Hello!"},
    {"role": "assistant", "content": "Hi there! How can I help you?"},
])

# Inspect compression results
print(f"Original tokens: {result.original_tokens}")
print(f"Compressed tokens: {result.compressed_tokens}")
print(f"Compression ratio: {result.compression_ratio:.1%}")
```

#### Custom Configuration

```python
from contextslim import ContextSlim, ContextSlimConfig, CompressionLevel

config = ContextSlimConfig(
    level=CompressionLevel.AGGRESSIVE,       # Aggressive compression
    preserve_system_messages=True,            # Keep system messages
    preserve_last_n_messages=3,               # Keep the last 3 messages
    max_context_tokens=4096,                  # Max context token count
    enable_dedup=True,                        # Enable message deduplication
    enable_truncation=True,                   # Enable truncation
    enable_json_compact=True,                 # Enable JSON compression
    enable_code_strip=True,                   # Enable code compression
    enable_importance_scoring=True,           # Enable importance scoring
)
slim = ContextSlim(config)
result = slim.compress(messages)
```

#### Context Analysis

```python
from contextslim import ContextSlim

slim = ContextSlim()
analysis = slim.analyze(messages)

# analysis includes:
# - Total token count
# - Per-role message distribution
# - Content type breakdown (text / code / JSON)
# - Message length distribution
```

#### Raw Text Compression

```python
from contextslim import ContextSlim

slim = ContextSlim()
result = slim.compress_raw(long_text)
print(result.compressed_content)
```

#### JSON Output

```python
from contextslim import ContextSlim

slim = ContextSlim()
result = slim.compress(messages)
json_output = result.to_json()  # Get structured JSON output
```

### CLI Full Reference

```bash
# Compress a file (supports JSON-formatted message lists)
contextslim compress input.json --level balanced --output result.json

# Specify compression level: light / balanced / aggressive
contextslim compress input.json --level aggressive

# Analyze context
contextslim analyze input.json

# Pipe input
cat messages.json | contextslim compress --level light

# Run demo
contextslim demo

# Check version
contextslim version
```

### Configuration Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `level` | `CompressionLevel` | `balanced` | Compression level: `light` / `balanced` / `aggressive` |
| `max_context_tokens` | `int` | `4096` | Maximum context token count |
| `preserve_system_messages` | `bool` | `True` | Whether to preserve system messages |
| `preserve_last_n_messages` | `int` | `2` | Number of recent messages to preserve from compression |
| `enable_dedup` | `bool` | `True` | Enable message deduplication |
| `enable_truncation` | `bool` | `True` | Enable long message truncation |
| `enable_json_compact` | `bool` | `True` | Enable JSON content compression |
| `enable_code_strip` | `bool` | `True` | Enable code block compression |
| `enable_importance_scoring` | `bool` | `True` | Enable importance scoring |

### Three-Level Compression Strategies

| Level | Strategy | Best For |
|-------|----------|----------|
| 🟢 **Light** | Dedup + basic whitespace compression only | Short conversations, ample context |
| 🟡 **Balanced** | Dedup + truncation + JSON/code compression + importance scoring | **Recommended for most use cases** |
| 🔴 **Aggressive** | All strategies enabled + aggressive truncation + deep compression | Severely constrained context, long conversations |

---

## 🏗️ Project Structure

```
contextslim/
├── src/contextslim/
│   ├── __init__.py              # 📦 Package entry, exports core API
│   ├── engine.py                # 🧠 Core compression engine
│   ├── models.py                # 📋 Data models (Message, CompressionResult, etc.)
│   ├── config.py                # ⚙️ Configuration (CompressionLevel, ContextSlimConfig)
│   ├── cli.py                   # 🖥️ CLI entry point
│   ├── compressors/
│   │   ├── base.py              # 🔧 Compressor base class
│   │   ├── json_compactor.py    # 📦 JSON compressor
│   │   ├── code_compactor.py    # 💻 Code compressor
│   │   ├── text_compactor.py    # 📝 Text compressor
│   │   ├── deduplicator.py      # 🔍 Message deduplicator
│   │   └── importance_scorer.py # ⭐ Importance scorer
│   └── utils/
│       └── helpers.py           # 🛠️ Utility functions
├── tests/
│   └── test_contextslim.py      # 🧪 Test cases
├── pyproject.toml               # 📦 Project configuration
├── LICENSE                      # 📄 MIT license
└── CONTRIBUTING.md              # 🤝 Contributing guide
```

---

## 💡 Design Philosophy & Roadmap

### Design Principles

ContextSlim's core design philosophy is **"just enough"**:

1. **Zero-Dependency Principle** — No external libraries, ensuring it runs directly in any Python environment
2. **Rules First** — Deterministic rules over probabilistic models; compression results are predictable and reproducible
3. **Progressive Compression** — Three intensity levels let users freely balance **information retention** vs. **token savings**
4. **Modular Architecture** — Each compressor operates independently; can be enabled or disabled individually for easy extension

### Roadmap

- [x] **v1.0.0** — Core compression engine, CLI tool, base compressors
- [ ] **v1.1.0** — Streaming message compression, custom compressor plugins
- [ ] **v1.2.0** — Turn-aware compression, semantic similarity deduplication
- [ ] **v2.0.0** — Optional ML acceleration backend, multilingual text optimization

---

## 📦 Packaging & Deployment Guide

### Install from Source

```bash
git clone https://github.com/gitstq/ContextSlim.git
cd ContextSlim
pip install -e .
```

### Build Distribution Packages

```bash
# Install build tools
pip install build

# Build sdist and wheel
python -m build

# Generated packages are in the dist/ directory
ls dist/
# contextslim-1.0.0.tar.gz
# contextslim-1.0.0-py3-none-any.whl
```

### Publish to PyPI

```bash
# Install twine
pip install twine

# Upload (verify in test environment first)
twine upload dist/*
```

### Docker Deployment (Optional)

```dockerfile
FROM python:3.8-slim
WORKDIR /app
COPY . .
RUN pip install -e .
ENTRYPOINT ["contextslim"]
```

```bash
docker build -t contextslim .
docker run contextslim version
```

---

## 🤝 Contributing

We welcome and appreciate every contributor! Whether it's fixing bugs, adding features, or improving documentation — your involvement makes ContextSlim better.

### Contribution Workflow

1. **Fork** this repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m "feat: add your feature"`
4. Push the branch: `git push origin feature/your-feature`
5. Submit a **Pull Request**

### Development Setup

```bash
git clone https://github.com/gitstq/ContextSlim.git
cd ContextSlim
pip install -e ".[dev]"
pytest
```

### Code Standards

- Follow **PEP 8** coding conventions
- All public APIs must include **docstrings**
- New features must include corresponding **unit tests**
- Commit messages follow the [Conventional Commits](https://www.conventionalcommits.org/) specification

For detailed contributing guidelines, please see [CONTRIBUTING.md](CONTRIBUTING.md).

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

```
MIT License

Copyright (c) 2024 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>
