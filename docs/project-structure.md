# 项目结构

> PPTXFlow 项目文件组织说明

---

## 目录树

```
pptxflow/
├── src/pptxflow/              # 源代码
│   ├── __init__.py            # 公共 API 导出
│   ├── __main__.py            # python -m pptxflow 入口
│   │
│   ├── cli.py                 # CLI 命令实现
│   │
│   ├── core/                  # 核心工作流模块
│   │   ├── __init__.py
│   │   ├── workflow.py        # 工作流状态机
│   │   ├── session.py         # 会话管理
│   │   └── steps.py           # 工作流步骤实现
│   │
│   ├── ai/                    # AI 服务模块
│   │   ├── __init__.py
│   │   ├── providers.py       # AI 提供商抽象层
│   │   ├── openai_.py         # OpenAI 适配器
│   │   ├── claude_.py         # Claude 适配器
│   │   └── reviewer.py        # 多 AI 审核服务
│   │
│   ├── parser/                # 文档解析模块
│   │   ├── __init__.py
│   │   ├── docx_parser.py     # Word 文档解析器
│   │   └── outline_extractor.py # 大纲提取器
│   │
│   ├── generator/             # PPT 生成模块
│   │   ├── __init__.py
│   │   ├── pptx_builder.py    # PPT 构建器
│   │   └── image_matcher.py   # 图片匹配器
│   │
│   ├── models/                # 数据模型
│   │   ├── __init__.py
│   │   ├── config.py          # 配置模型
│   │   ├── document.py        # 文档模型
│   │   ├── outline.py         # 大纲模型
│   │   └── review.py          # 审核模型
│   │
│   └── config/                # 配置管理
│       ├── __init__.py
│       └── settings.py        # 设置加载
│
├── tests/                     # 测试目录
│   ├── __init__.py
│   ├── conftest.py            # pytest fixtures
│   └── test_*.py              # 测试文件
│
├── pyproject.toml             # 项目配置
├── README.md                  # 项目说明
└── docs/                      # 文档目录
    ├── project-structure.md   # 本文档
    ├── workflow.md            # 工作流详细说明
    ├── cli-reference.md       # CLI 命令参考
    └── configuration.md       # 配置详细说明
```

---

## 模块说明

### 1. CLI 模块 (`cli.py`)

**职责**: 命令行接口，用户交互入口

**导出**:
- `app` - Typer 应用实例

**命令**:
| 命令 | 函数 | 说明 |
|------|------|------|
| `init` | `init()` | 创建新项目 |
| `build` | `build()` | 构建 PPT |
| `config` | `config()` | 配置管理 |
| `status` | `status()` | 项目状态 |
| `review` | `review()` | AI 审核 |

**依赖**:
- `typer` - CLI 框架
- `rich` - 终端输出
- `core.workflow` - 工作流引擎
- `config.settings` - 配置加载

---

### 2. Core 模块 (`core/`)

#### `workflow.py` - 工作流状态机

**职责**: 管理构建流程的状态转换

**导出**:
| 类/枚举 | 说明 |
|---------|------|
| `WorkflowState` | 工作流状态枚举 |
| `WorkflowContext` | 工作流上下文 |
| `StepResult` | 步骤执行结果 |
| `Workflow` | 工作流引擎 |

**状态枚举**:
```python
class WorkflowState(Enum):
    INIT = auto()
    SELECT_AI = auto()
    LOAD_DOC = auto()
    EXTRACT_OUTLINE = auto()
    REVIEW_OUTLINE = auto()
    PLAN_STRUCTURE = auto()
    REVIEW_PLAN = auto()
    CHECK_RESOURCES = auto()
    REQUEST_PERMISSION = auto()
    AI_EXPAND = auto()
    BUILD_PPT = auto()
    AI_REVIEW = auto()
    USER_CONFIRM = auto()
    COMPLETE = auto()
    ERROR = auto()
```

#### `session.py` - 会话管理

**职责**: 管理构建会话的持久化

**导出**:
| 类 | 说明 |
|----|------|
| `Session` | 会话数据类 |

**功能**:
- 会话创建/加载/保存
- 状态持久化
- 元数据管理

#### `steps.py` - 工作流步骤

**职责**: 实现各个工作流步骤

**导出**:
| 函数 | 说明 |
|------|------|
| `step_select_ai` | 选择 AI 提供商 |
| `step_load_doc` | 加载文档 |
| `step_extract_outline` | 提取大纲 |
| `step_plan_structure` | 规划结构 |
| `step_check_resources` | 检查资源 |
| `step_build_ppt` | 构建 PPT |
| `step_ai_review` | AI 审核 |
| `step_complete` | 完成工作流 |

---

### 3. AI 模块 (`ai/`)

#### `providers.py` - AI 提供商抽象

**职责**: 定义 AI 提供商接口和注册机制

**导出**:
| 类 | 说明 |
|----|------|
| `AIProvider` | AI 提供商抽象基类 |
| `ProviderRegistry` | 提供商注册表 |

**AIProvider 接口**:
```python
class AIProvider(ABC):
    async def generate(prompt: str, system_prompt: str | None = None) -> str
    async def stream(prompt: str, system_prompt: str | None = None) -> AsyncIterator[str]
```

**ProviderRegistry 方法**:
```python
ProviderRegistry.register(name: str, provider: type[AIProvider])
ProviderRegistry.get(name: str) -> type[AIProvider] | None
ProviderRegistry.create(name: str, **kwargs) -> AIProvider
ProviderRegistry.list_providers() -> list[str]
```

#### `openai_.py` - OpenAI 适配器

**职责**: OpenAI API 集成

**导出**:
| 类 | 说明 |
|----|------|
| `OpenAIProvider` | OpenAI 提供商实现 |

**支持模型**:
- GPT-4o
- GPT-4o-mini
- GPT-4-turbo
- o1 系列

#### `claude_.py` - Claude 适配器

**职责**: Anthropic Claude API 集成

**导出**:
| 类 | 说明 |
|----|------|
| `ClaudeProvider` | Claude 提供商实现 |

**支持模型**:
- Claude Sonnet 4
- Claude Opus 4
- Claude Haiku

#### `reviewer.py` - 审核服务

**职责**: 多 AI 审核协调

**导出**:
| 类 | 说明 |
|----|------|
| `ReviewerService` | ChatGPTBox 审核服务 |
| `DirectReviewerService` | 直接 API 审核服务 |

**方法**:
```python
async def review(content: str, reviewers: list, criteria: list) -> ReviewReport
def review_sync(content: str, reviewers: list, criteria: list) -> ReviewReport
```

---

### 4. Parser 模块 (`parser/`)

#### `docx_parser.py` - Word 解析器

**职责**: 解析 Word 文档结构

**导出**:
| 类 | 说明 |
|----|------|
| `DocxParser` | Word 文档解析器 |

**方法**:
```python
def parse(input_path: Path) -> ParsedDocument
```

**解析内容**:
- 文档标题
- 段落内容
- 标题层级
- 文档元数据

#### `outline_extractor.py` - 大纲提取器

**职责**: 从文档提取大纲并生成计划

**导出**:
| 类 | 说明 |
|----|------|
| `OutlineExtractor` | 大纲提取器 |

**方法**:
```python
def extract(document: ParsedDocument) -> Outline
def generate_plan(outline: Outline, available_images: list) -> PresentationPlan
def match_images(plan: PresentationPlan, available_images: list) -> PresentationPlan
```

---

### 5. Generator 模块 (`generator/`)

#### `pptx_builder.py` - PPT 构建器

**职责**: 生成 PowerPoint 文件

**导出**:
| 类 | 说明 |
|----|------|
| `PPTXBuilder` | PPT 构建器 |

**方法**:
```python
def build(plan: PresentationPlan, document: ParsedDocument) -> Path
```

**功能**:
- 创建演示文稿
- 添加幻灯片
- 设置布局
- 插入图片
- 保存文件

#### `image_matcher.py` - 图片匹配器

**职责**: 匹配图片到幻灯片

**导出**:
| 类 | 说明 |
|----|------|
| `ImageMatcher` | 图片匹配器 |

**方法**:
```python
def match(suggestion: str) -> Path | None
def suggest_images(slide_title: str, slide_content: str) -> list[str]
```

---

### 6. Models 模块 (`models/`)

#### `config.py` - 配置模型

**导出**:
| 类 | 说明 |
|----|------|
| `ProviderConfig` | AI 提供商配置 |
| `ReviewerConfig` | 审核官配置 |
| `ReviewSettings` | 审核设置 |
| `WorkspaceSettings` | 工作目录设置 |
| `Settings` | 全局设置 |

#### `document.py` - 文档模型

**导出**:
| 类 | 说明 |
|----|------|
| `Section` | 文档章节 |
| `ParsedDocument` | 解析后的文档 |
| `ImageInfo` | 图片信息 |
| `Workspace` | 工作目录 |

#### `outline.py` - 大纲模型

**导出**:
| 类 | 说明 |
|----|------|
| `OutlineItem` | 大纲条目 |
| `Outline` | 文档大纲 |
| `SlidePlan` | 幻灯片计划 |
| `PresentationPlan` | 演示计划 |

#### `review.py` - 审核模型

**导出**:
| 类 | 说明 |
|----|------|
| `ReviewResult` | 单个审核结果 |
| `ReviewReport` | 审核报告汇总 |

---

### 7. Config 模块 (`config/`)

#### `settings.py` - 设置管理

**导出**:
| 函数 | 说明 |
|------|------|
| `find_config_file()` | 查找配置文件 |
| `load_settings()` | 加载设置 |
| `save_settings()` | 保存设置 |
| `create_default_config()` | 创建默认配置 |

**配置优先级**:
1. CLI 参数
2. 环境变量
3. 配置文件
4. 默认值

---

## 命名约定

| 类型 | 约定 | 示例 |
|------|------|------|
| 文件 | `snake_case.py` | `docx_parser.py` |
| 类 | `PascalCase` | `DocxParser` |
| 函数 | `snake_case` | `parse_document()` |
| 常量 | `UPPER_SNAKE_CASE` | `DEFAULT_TIMEOUT` |
| 私有方法 | `_leading_underscore` | `_extract_title()` |
| 避免内置名冲突 | `trailing_underscore` | `openai_.py` |

---

## 导入模式

### 公共 API 导出

每个模块的 `__init__.py` 定义公共 API：

```python
# src/pptxflow/__init__.py
from pptxflow.core.workflow import Workflow, WorkflowState
from pptxflow.models.config import Settings

__all__ = [
    "Workflow",
    "WorkflowState",
    "Settings",
]
```

### TYPE_CHECKING 模式

用于避免循环导入：

```python
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pptxflow.models.outline import Outline
```

### 懒加载模式

用于可选依赖：

```python
def build(self):
    try:
        from pptx import Presentation
    except ImportError as e:
        raise ImportError("pip install python-pptx") from e
```

---

## 测试结构

```
tests/
├── __init__.py
├── conftest.py           # 共享 fixtures
├── test_cli.py           # CLI 测试
├── test_workflow.py      # 工作流测试
├── test_providers.py     # AI 提供商测试
├── test_parser.py        # 解析器测试
├── test_generator.py     # 生成器测试
└── test_models.py        # 模型测试
```

---

## 扩展指南

### 添加新的 AI 提供商

1. 在 `ai/` 目录创建新文件：`ai/newprovider_.py`

2. 实现 `AIProvider` 接口：

```python
from pptxflow.ai.providers import AIProvider, ProviderRegistry

class NewProvider(AIProvider):
    async def generate(self, prompt: str, ...) -> str:
        # 实现生成逻辑
        pass

# 注册提供商
ProviderRegistry.register("newprovider", NewProvider)
```

3. 在 `ai/__init__.py` 中导入

### 添加新的工作流步骤

1. 在 `core/steps.py` 中定义步骤函数：

```python
def step_new_step(ctx: WorkflowContext) -> StepResult:
    # 实现步骤逻辑
    return StepResult.ok(next_state=WorkflowState.NEXT)
```

2. 在 `WorkflowState` 枚举中添加状态

3. 在 `Workflow` 中注册步骤

### 添加新的 CLI 命令

在 `cli.py` 中添加：

```python
@app.command()
def new_command(...):
    """命令说明"""
    # 实现命令逻辑
    pass
```
