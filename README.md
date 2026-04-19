# PPTXFlow

**人机协作 PPT 构建工具**

核心理念：**人主导，AI 辅助**

---

## 概述

PPTXFlow 是一个命令行工具，用于人机协作构建 PowerPoint 演示文稿。

### 核心原则

| 原则 | 说明 |
|------|------|
| **人主导** | AI 不主动修改内容，所有创作需要人确认 |
| **资料驱动** | 文档和图片由人提供，AI 只读取和处理 |
| **逐步确认** | 每个关键步骤都需要人审核批准 |
| **多AI审核** | 最终生成后由 1-3 位 AI 审核官独立审核 |

---

## 安装

```bash
pip install pptxflow
```

开发模式安装：

```bash
pip install -e ".[dev]"
```

---

## 快速开始

```bash
# 1. 创建新项目
pptxflow init my-presentation

# 2. 进入项目目录
cd my-presentation

# 3. 放入文档和图片
#    - docx/your-document.docx  <- Word 文档
#    - picture/your-images.png  <- 图片素材

# 4. 开始构建
pptxflow build
```

---

## 项目结构

```
pptxflow/
├── src/pptxflow/
│   ├── __init__.py              # 公共 API 导出
│   ├── __main__.py              # python -m pptxflow 入口
│   │
│   ├── cli.py                   # CLI 命令实现
│   │
│   ├── core/                    # 核心工作流
│   │   ├── __init__.py
│   │   ├── workflow.py          # 工作流状态机
│   │   ├── session.py           # 会话管理
│   │   └── steps.py             # 工作流步骤实现
│   │
│   ├── ai/                      # AI 服务
│   │   ├── __init__.py
│   │   ├── providers.py         # AI 提供商抽象层
│   │   ├── openai_.py           # OpenAI 适配器
│   │   ├── claude_.py           # Claude 适配器
│   │   └── reviewer.py          # 多 AI 审核服务
│   │
│   ├── parser/                  # 文档解析
│   │   ├── __init__.py
│   │   ├── docx_parser.py       # Word 文档解析器
│   │   └── outline_extractor.py # 大纲提取器
│   │
│   ├── generator/               # PPT 生成
│   │   ├── __init__.py
│   │   ├── pptx_builder.py      # PPT 构建器
│   │   └── image_matcher.py     # 图片匹配器
│   │
│   ├── models/                  # 数据模型
│   │   ├── __init__.py
│   │   ├── config.py            # 配置模型
│   │   ├── document.py          # 文档模型
│   │   ├── outline.py           # 大纲模型
│   │   └── review.py            # 审核模型
│   │
│   └── config/                  # 配置管理
│       ├── __init__.py
│       └── settings.py          # 设置加载
│
├── tests/                       # 测试
├── pyproject.toml               # 项目配置
└── README.md                    # 本文档
```

---

## CLI 命令

### `pptxflow init`

创建新的 PPTXFlow 项目。

```bash
pptxflow init <project-name> [options]

参数:
  project-name          项目名称

选项:
  --path, -p PATH       父目录路径 (默认: 当前目录)
```

**示例：**

```bash
# 在当前目录创建
pptxflow init my-presentation

# 在指定目录创建
pptxflow init my-presentation --path ~/projects
```

**创建的目录结构：**

```
my-presentation/
├── docx/      <- 放入 Word 文档
├── picture/   <- 放入图片素材
└── output/    <- 生成的 PPT
```

---

### `pptxflow build`

构建 PPT（交互式工作流）。

```bash
pptxflow build [project-path] [options]

参数:
  project-path          项目目录 (默认: 当前目录)

选项:
  --config, -c PATH     配置文件路径
  --provider NAME       指定 AI 提供商
  --auto                跳过确认提示 (自动化模式)
  --verbose             详细输出
```

**示例：**

```bash
# 在当前目录构建
pptxflow build

# 指定项目目录
pptxflow build ./my-presentation

# 使用特定提供商
pptxflow build --provider claude

# 自动化模式 (跳过确认)
pptxflow build --auto
```

---

### `pptxflow config`

管理配置。

```bash
pptxflow config [options]

选项:
  --show                显示当前配置
  --generate, -g        生成示例配置文件
  --output, -o PATH     输出路径
```

**示例：**

```bash
# 显示当前配置
pptxflow config --show

# 生成配置文件到默认位置
pptxflow config --generate

# 生成到指定位置
pptxflow config --generate -o ./pptxflow.yaml
```

---

### `pptxflow status`

显示项目状态。

```bash
pptxflow status [project-path]

参数:
  project-path          项目目录 (默认: 当前目录)
```

**输出：**
- 文档列表
- 图片列表
- 配置信息

---

### `pptxflow review`

对现有 PPT 进行 AI 审核。

```bash
pptxflow review <ppt-path> [options]

参数:
  ppt-path              PPT 文件路径

选项:
  --config, -c PATH     配置文件路径
```

---

## 工作流程

### 状态机流程图

```
┌─────────────────────────────────────────────────────────────────┐
│                        PPTXFlow Workflow                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  INIT ──► SELECT_AI ──► LOAD_DOC ──► EXTRACT_OUTLINE           │
│                                     │                           │
│                                     ▼                           │
│                          ┌─────────────────┐                    │
│                          │  用户审核大纲   │◄──┐                │
│                          └────────┬────────┘   │                │
│                                   │            │                │
│                      ┌────────────┼────────────┤                │
│                      ▼            ▼            │                │
│                   [通过]      [修改]───────────┘                │
│                      │                                          │
│                      ▼                                          │
│               PLAN_STRUCTURE                                    │
│                      │                                          │
│                      ▼                                          │
│               ┌─────────────────┐                               │
│               │  用户审核规划   │◄──┐                           │
│               └────────┬────────┘   │                           │
│                        │            │                           │
│           ┌────────────┼────────────┤                           │
│           ▼            ▼            │                           │
│        [通过]      [修改]───────────┘                           │
│           │                                                     │
│           ▼                                                     │
│     CHECK_RESOURCES                                             │
│           │                                                     │
│           ├─[资源充足]──► BUILD_PPT                             │
│           │                          │                          │
│           └─[资源不足]──► REQUEST_PERMISSION                    │
│                                      │                          │
│                           ┌──────────┼──────────┐               │
│                           ▼          ▼          ▼               │
│                        [扩写]    [跳过]    [取消]               │
│                           │          │                          │
│                           ▼          │                          │
│                     AI_EXPAND ──────►│                          │
│                                      ▼                          │
│                                 BUILD_PPT                       │
│                                      │                          │
│                                      ▼                          │
│                              AI_REVIEW                           │
│                                      │                          │
│                                      ▼                          │
│                              ┌──────────────┐                   │
│                              │  用户确认    │◄──┐               │
│                              └──────┬───────┘   │               │
│                                     │           │               │
│                        ┌────────────┼───────────┤               │
│                        ▼            ▼           │               │
│                     [通过]     [修改]───────────┘               │
│                        │                                        │
│                        ▼                                        │
│                    COMPLETE                                     │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 交互示例

```
$ pptxflow build my-presentation

Workspace: ./my-presentation/
+-- docx/        <- Word documents
+-- picture/     <- Images
+-- output/      <- Generated PPTs

Select AI provider:
  [1] openai (default)
  [2] claude
  [3] ollama

Select [1-3]: 1

Loading document: 产品介绍.docx ... OK

Extracted outline:
+--------------------------------------+
| 1. 产品概述                          |
| 2. 核心功能                          |
|    2.1 功能一                        |
|    2.2 功能二                        |
| 3. 技术架构                          |
| 4. 应用场景                          |
| 5. 总结与展望                        |
+--------------------------------------+

Is the outline correct? [Y/n]: Y

PPT Structure Plan:
+----+--------------+--------+--------------+
| #  | Title        | Image  | Notes        |
+----+--------------+--------+--------------+
| 1  | Cover        | Yes    | Product Logo |
| 2  | Overview     | Optional | -         |
| 3  | Feature 1    | Yes    | Screenshot   |
| 4  | Feature 2    | Yes    | Screenshot   |
| 5  | Architecture | Yes    | Diagram      |
| 6  | Use Cases    | Optional | Example   |
| 7  | Summary      | No     | -            |
+----+--------------+--------+--------------+

Total: 7 slides, 4 images needed

Is the plan OK? [Y/n]: Y

Checking resources...
Missing images:
  - Application scenario image (optional)

How to handle missing images? [AI help / Skip / Cancel]: Skip

Building PPT...
[====================] 100%

Output: output/产品介绍.pptx

Starting AI review...
  Reviewer 1 (GPT-4o): Analyzing...
  Reviewer 2 (Claude Sonnet): Analyzing...

Review Report:
+------------------------------------------+
| Reviewer 1 (GPT-4o)                      |
+------------------------------------------+
| + Clear structure, logical flow          |
| + Good visual hierarchy                  |
| ~ Suggestion: Add more data on slide 3   |
| Score: 8.5/10                            |
+------------------------------------------+
| Reviewer 2 (Claude Sonnet)               |
+------------------------------------------+
| + Concise content, key points highlighted|
| + Professional tone                      |
| Score: 9.0/10                            |
+------------------------------------------+

Average Score: 8.75/10
Result: PASSED

Need modifications? [y/N]: N

OK PPT build complete!
Output: output/产品介绍.pptx
```

---

## 配置

### 配置文件位置

按优先级搜索：

1. `./pptxflow.yaml` (当前目录)
2. `./pptxflow.yml`
3. `~/.config/pptxflow/config.yaml` (用户配置)
4. `~/.pptxflow/config.yaml` (备选用户配置)

### 配置文件格式

```yaml
# AI 提供商配置
providers:
  openai:
    api_key: ${OPENAI_API_KEY}  # 使用环境变量
    model: gpt-4o
  claude:
    api_key: ${ANTHROPIC_API_KEY}
    model: claude-sonnet-4-20250514
  ollama:
    api_base_url: http://localhost:11434
    model: llama3

# 默认提供商
default_provider: openai

# AI 审核配置
review:
  enabled: true
  chatgptbox_url: http://127.0.0.1:18080
  reviewers:
    - model: gpt-4o
      name: "Reviewer A (Creative)"
      focus:
        - Structure
        - Expression
        - Creativity
    - model: claude-sonnet-4-20250514
      name: "Reviewer B (Logic)"
      focus:
        - Logic
        - Data
        - Accuracy
  timeout: 60

# 工作目录设置
workspace:
  docx_dir: docx
  picture_dir: picture
  output_dir: output

# 处理设置
auto_confirm: false
verbose: false
```

### 环境变量

| 变量 | 说明 |
|------|------|
| `OPENAI_API_KEY` | OpenAI API 密钥 |
| `ANTHROPIC_API_KEY` | Anthropic API 密钥 |
| `PPTXFLOW_DEFAULT_PROVIDER` | 默认 AI 提供商 |

---

## AI 审核服务

### ChatGPTBox 集成

PPTXFlow 通过 ChatGPTBox API Server Bridge 进行多 AI 审核：

1. **启动 ChatGPTBox API 服务**

```bash
# 需要先安装 ChatGPTBox 浏览器扩展
npm run api-server  # 在 chatGPTBox 项目目录
```

2. **配置审核服务**

```yaml
review:
  enabled: true
  chatgptbox_url: http://127.0.0.1:18080
```

### 直接 API 调用

如果不使用 ChatGPTBox，可以直接调用 AI API：

```yaml
review:
  enabled: true
  # 不设置 chatgptbox_url，将直接调用配置的提供商 API
```

### 审核官配置

每个审核官可以配置：

| 字段 | 说明 |
|------|------|
| `model` | 使用的模型 |
| `name` | 显示名称 |
| `focus` | 审核关注点列表 |
| `system_prompt` | 自定义系统提示 (可选) |

---

## 开发

### 运行测试

```bash
pytest
```

### 代码质量

```bash
# Lint
ruff check src/

# Format
ruff format src/

# Type check
mypy src/
```

### 项目依赖

**核心依赖：**
- `typer` - CLI 框架
- `rich` - 终端输出
- `pydantic` - 数据验证
- `python-docx` - Word 文档解析
- `python-pptx` - PPT 生成
- `httpx` - HTTP 客户端

**可选依赖：**
- `openai` - OpenAI API
- `anthropic` - Claude API

---

## 许可证

MIT License

---

## 参考

- [Trellis](https://docs.trytrellis.app/zh) - CLI 架构和多 Agent 协作参考
- [ChatGPTBox](https://github.com/Bin-Huang/chatGPTBox) - 多 AI 提供商集成参考
