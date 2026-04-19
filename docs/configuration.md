# 配置详细说明

> PPTXFlow 配置系统完整指南

---

## 配置文件位置

PPTXFlow 按以下顺序搜索配置文件，使用第一个找到的：

| 优先级 | 路径 | 说明 |
|--------|------|------|
| 1 | `./pptxflow.yaml` | 项目目录（最高优先级） |
| 2 | `./pptxflow.yml` | 项目目录（备选） |
| 3 | `~/.config/pptxflow/config.yaml` | 用户配置 |
| 4 | `~/.pptxflow/config.yaml` | 用户配置（备选） |

---

## 完整配置示例

```yaml
# ===========================================
# PPTXFlow Configuration File
# ===========================================

# -------------------------------------------
# AI 提供商配置
# -------------------------------------------
providers:
  # OpenAI 配置
  openai:
    api_key: ${OPENAI_API_KEY}    # 使用环境变量
    api_base_url: null            # 自定义 API 端点（可选）
    model: gpt-4o                 # 默认模型
    extra_params:                 # 额外参数
      temperature: 0.7
      max_tokens: 2000

  # Claude 配置
  claude:
    api_key: ${ANTHROPIC_API_KEY}
    api_base_url: null
    model: claude-sonnet-4-20250514
    extra_params:
      temperature: 0.7
      max_tokens: 2000

  # Ollama（本地模型）
  ollama:
    api_base_url: http://localhost:11434
    model: llama3
    extra_params:
      temperature: 0.8

  # 自定义 API（兼容 OpenAI 格式）
  custom:
    api_key: ${CUSTOM_API_KEY}
    api_base_url: https://api.example.com/v1
    model: custom-model

# 默认使用的提供商
default_provider: openai

# -------------------------------------------
# AI 审核配置
# -------------------------------------------
review:
  # 是否启用 AI 审核
  enabled: true
  
  # ChatGPTBox API 服务器地址
  chatgptbox_url: http://127.0.0.1:18080
  
  # 审核超时时间（秒）
  timeout: 60
  
  # 审核官列表
  reviewers:
    # 审核官 1 - 创意方向
    - model: gpt-4o
      name: "Reviewer A (Creative)"
      focus:
        - Structure
        - Expression
        - Creativity
      system_prompt: null  # 可选：自定义系统提示
    
    # 审核官 2 - 逻辑方向
    - model: claude-sonnet-4-20250514
      name: "Reviewer B (Logic)"
      focus:
        - Logic
        - Data
        - Accuracy
    
    # 审核官 3 - 本地模型
    - model: llama3
      name: "Reviewer C (Local)"
      focus:
        - Grammar
        - Clarity

# -------------------------------------------
# 工作目录配置
# -------------------------------------------
workspace:
  # 文档目录名
  docx_dir: docx
  
  # 图片目录名
  picture_dir: picture
  
  # 输出目录名
  output_dir: output

# -------------------------------------------
# 处理设置
# -------------------------------------------

# 自动确认所有提示（用于自动化）
auto_confirm: false

# 详细输出
verbose: false
```

---

## 配置项说明

### providers

AI 提供商配置，支持多个提供商。

| 字段 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `api_key` | str | 部分* | API 密钥 |
| `api_base_url` | str | 否 | 自定义 API 端点 |
| `model` | str | 是 | 默认使用的模型 |
| `extra_params` | dict | 否 | 额外的 API 参数 |

*\* 本地模型（如 Ollama）可能不需要 API 密钥*

#### 支持的提供商

| 名称 | 说明 | 需要安装 |
|------|------|----------|
| `openai` | OpenAI API | `pip install openai` |
| `claude` / `anthropic` | Anthropic Claude | `pip install anthropic` |
| `ollama` | 本地 Ollama | 无需额外安装 |

#### 环境变量替换

使用 `${VAR_NAME}` 语法引用环境变量：

```yaml
providers:
  openai:
    api_key: ${OPENAI_API_KEY}
```

环境变量在加载时自动替换，如果未设置则保留原值。

### default_provider

默认使用的 AI 提供商名称。

```yaml
default_provider: openai
```

### review

AI 审核相关配置。

#### review.enabled

是否启用 AI 审核。

```yaml
review:
  enabled: true
```

#### review.chatgptbox_url

ChatGPTBox API 服务器地址。

```yaml
review:
  chatgptbox_url: http://127.0.0.1:18080
```

如果不设置此选项，将直接调用配置的 AI 提供商 API。

#### review.timeout

审核超时时间（秒）。

```yaml
review:
  timeout: 60
```

#### review.reviewers

审核官配置列表。每个审核官配置：

| 字段 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `model` | str | 是 | 使用的模型 |
| `name` | str | 是 | 显示名称 |
| `focus` | list[str] | 否 | 审核关注点 |
| `system_prompt` | str | 否 | 自定义系统提示 |

```yaml
reviewers:
  - model: gpt-4o
    name: "Creative Reviewer"
    focus:
      - Structure
      - Expression
```

### workspace

工作目录结构配置。

```yaml
workspace:
  docx_dir: docx
  picture_dir: picture
  output_dir: output
```

### auto_confirm

自动确认所有用户提示。

```yaml
auto_confirm: false
```

**注意**: 设置为 `true` 时，所有交互式确认都会自动选择默认选项。

### verbose

启用详细输出。

```yaml
verbose: false
```

---

## 配置优先级

配置值按以下优先级加载（从高到低）：

1. **CLI 参数**: `--provider`, `--auto`, `--verbose`
2. **环境变量**: `PPTXFLOW_*`
3. **配置文件**: `pptxflow.yaml`
4. **代码默认值**

### 环境变量映射

环境变量使用 `PPTXFLOW_` 前缀，嵌套使用 `__` 分隔：

| 配置路径 | 环境变量 |
|----------|----------|
| `default_provider` | `PPTXFLOW_DEFAULT_PROVIDER` |
| `review.enabled` | `PPTXFLOW_REVIEW__ENABLED` |
| `workspace.docx_dir` | `PPTXFLOW_WORKSPACE__DOCX_DIR` |

---

## 不同场景的配置

### 开发环境

```yaml
providers:
  openai:
    api_key: ${OPENAI_API_KEY}
    model: gpt-4o-mini  # 使用更便宜的模型

default_provider: openai

review:
  enabled: false  # 开发时跳过审核

verbose: true
```

### 生产环境

```yaml
providers:
  openai:
    api_key: ${OPENAI_API_KEY}
    model: gpt-4o
  claude:
    api_key: ${ANTHROPIC_API_KEY}
    model: claude-sonnet-4-20250514

default_provider: openai

review:
  enabled: true
  reviewers:
    - model: gpt-4o
      name: "Quality Reviewer"
      focus: [Structure, Content, Accuracy]
    - model: claude-sonnet-4-20250514
      name: "Style Reviewer"
      focus: [Expression, Visual]

auto_confirm: false
verbose: false
```

### 本地模型（无网络）

```yaml
providers:
  ollama:
    api_base_url: http://localhost:11434
    model: llama3

default_provider: ollama

review:
  enabled: true
  reviewers:
    - model: llama3
      name: "Local Reviewer"
      focus: [Content, Clarity]

workspace:
  docx_dir: docx
  picture_dir: picture
  output_dir: output
```

### CI/CD 自动化

```yaml
providers:
  openai:
    api_key: ${OPENAI_API_KEY}
    model: gpt-4o

default_provider: openai

review:
  enabled: true
  reviewers:
    - model: gpt-4o-mini  # 快速审核
      name: "CI Reviewer"

auto_confirm: true  # 无交互
verbose: false
```

---

## 配置验证

PPTXFlow 使用 Pydantic 进行配置验证。无效配置会抛出错误：

```python
# 无效配置示例
providers:
  openai:
    # 缺少 model 字段
    api_key: sk-xxx

# 错误: model field required
```

### 验证规则

| 字段 | 规则 |
|------|------|
| `providers.*.model` | 必需 |
| `review.timeout` | >= 1 |
| `workspace.*` | 非空字符串 |

---

## 编程方式使用配置

```python
from pptxflow.config import load_settings, find_config_file
from pptxflow.models.config import Settings

# 加载配置
settings = load_settings()

# 指定配置文件
settings = load_settings(Path("./custom-config.yaml"))

# 直接创建配置
settings = Settings(
    providers={
        "openai": ProviderConfig(
            api_key="sk-xxx",
            model="gpt-4o"
        )
    },
    default_provider="openai"
)

# 保存配置
from pptxflow.config import save_settings
save_settings(settings, Path("./output-config.yaml"))
```

---

## 故障排除

### 配置未生效

检查配置文件位置：

```bash
pptxflow config --show
```

输出会显示使用的配置文件路径。

### 环境变量未替换

确保环境变量已设置：

```bash
# 检查
echo $OPENAI_API_KEY

# 设置
export OPENAI_API_KEY=sk-xxx
```

### API 密钥错误

检查密钥格式：

```yaml
# 正确
api_key: ${OPENAI_API_KEY}

# 错误（不会替换）
api_key: "$OPENAI_API_KEY"
api_key: "{{OPENAI_API_KEY}}"
```
