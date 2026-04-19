# PPT PLUX 开发者文档

> 面向开发者的技术文档

---

## 目录

1. [架构概述](#架构概述)
2. [模块详解](#模块详解)
3. [数据模型](#数据模型)
4. [扩展开发](#扩展开发)
5. [测试指南](#测试指南)
6. [发布流程](#发布流程)
7. [贡献指南](#贡献指南)

---

## 架构概述

### 系统架构图

```
┌─────────────────────────────────────────────────────────────┐
│                         CLI Layer                           │
│                    (cli.py - Typer)                         │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                       Pipeline Layer                        │
│               (pipeline.py - generate_ppt)                  │
└─────────────────────────────────────────────────────────────┘
                              │
          ┌───────────────────┼───────────────────┐
          ▼                   ▼                   ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│   Core Layer    │ │    AI Layer     │ │ Template Layer  │
│  (parser.py)    │ │  (openai_.py)   │ │   (base.py)     │
│  (generator.py) │ │  (stability.py) │ │                 │
│   (models.py)   │ │  (content.py)   │ │                 │
└─────────────────┘ └─────────────────┘ └─────────────────┘
          │                   │                   │
          └───────────────────┼───────────────────┘
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    Configuration Layer                      │
│                  (config/settings.py)                       │
└─────────────────────────────────────────────────────────────┘
```

### 数据流

```
Word 文档 (.docx)
      │
      ▼ WordParser.parse()
DocumentStructure
      │
      ├──────────────┐
      ▼              ▼
ContentProcessor   ImageSuggester
      │              (AI 可选)
      ▼
DocumentStructure (处理后的)
      │
      ▼ PPTGenerator.generate()
PPT 文件 (.pptx)
```

---

## 模块详解

### 目录结构

```
src/pptplux/
├── __init__.py          # 包入口，导出公共 API
├── __main__.py          # python -m pptplux 入口
├── cli.py               # CLI 命令定义
│
├── core/                # 核心功能模块
│   ├── __init__.py
│   ├── models.py        # Pydantic 数据模型
│   ├── parser.py        # Word 文档解析器
│   ├── generator.py     # PPT 生成器
│   └── pipeline.py      # 主流水线函数
│
├── ai/                  # AI 服务模块
│   ├── __init__.py
│   ├── base.py          # AI 服务基类
│   ├── openai_.py       # OpenAI 适配器
│   ├── stability.py     # Stability AI 适配器
│   └── content.py       # AI 内容处理器
│
├── config/              # 配置管理模块
│   ├── __init__.py
│   └── settings.py      # 配置加载和管理
│
├── templates/           # 模板管理模块
│   ├── __init__.py
│   └── base.py          # 模板管理器
│
└── utils/               # 工具函数模块
    ├── __init__.py
    └── helpers.py       # 通用工具函数
```

### 核心模块 (core)

#### models.py - 数据模型

定义了系统中所有的 Pydantic 模型：

```python
# 主要模型类
class SlideContent(BaseModel):
    """单张幻灯片的内容"""
    title: str
    layout: SlideLayoutType
    content_type: ContentType
    text: str | None
    bullets: list[BulletItem]
    speaker_notes: str | None

class DocumentStructure(BaseModel):
    """解析后的文档结构"""
    title: str
    author: str | None
    sections: list[DocumentSection]
    all_slides: list[SlideContent]

class ConversionConfig(BaseModel):
    """转换配置"""
    input_path: Path
    output_path: Path | None
    template_path: Path | None
    ai_image_provider: AIProviderConfig | None
    ai_content_provider: AIProviderConfig | None
    ai_features: AIContentFeatures

class ConversionResult(BaseModel):
    """转换结果"""
    success: bool
    output_path: Path | None
    slides_count: int
    errors: list[str]
```

#### parser.py - 文档解析器

```python
class WordParser:
    """Word 文档解析器"""
    
    def parse(self, input_path: Path) -> DocumentStructure:
        """
        解析 Word 文档
        
        流程:
        1. 读取 .docx 文件
        2. 提取文档元数据（标题、作者）
        3. 按标题层级划分章节
        4. 为每个章节生成幻灯片
        
        返回: DocumentStructure
        """
```

#### generator.py - PPT 生成器

```python
class PPTGenerator:
    """PPT 生成器"""
    
    def __init__(self, config: ConversionConfig):
        """初始化生成器"""
    
    def generate(self, document: DocumentStructure) -> Path:
        """
        生成 PPT 文件
        
        流程:
        1. 加载模板或创建空白演示文稿
        2. 添加标题页（如配置）
        3. 为每个 SlideContent 创建幻灯片
        4. 保存 .pptx 文件
        
        返回: 输出文件路径
        """
```

#### pipeline.py - 主流水线

```python
def generate_ppt(
    input_path: Path | str,
    output_path: Path | str | None = None,
    template_path: Path | str | None = None,
    config: ConversionConfig | None = None,
) -> ConversionResult:
    """
    主入口函数 - Word 转 PPT
    
    流程:
    1. 构建配置（如未提供）
    2. 解析 Word 文档
    3. 生成 PPT 文件
    4. 返回结果
    """

async def generate_ppt_async(...) -> ConversionResult:
    """异步版本"""
```

### AI 模块 (ai)

#### base.py - AI 服务基类

```python
class AIServiceBase(ABC):
    """AI 服务抽象基类"""
    
    @abstractmethod
    async def generate_image(
        self, prompt: str, size: tuple[int, int]
    ) -> ImageGenerationResult:
        """生成图片"""
    
    @abstractmethod
    async def generate_text(
        self, prompt: str, system_prompt: str | None
    ) -> str:
        """生成文本"""
```

#### openai_.py - OpenAI 适配器

```python
class OpenAIService(AIServiceBase):
    """OpenAI API 适配器"""
    
    # 支持的功能:
    # - 图片生成: DALL-E 2, DALL-E 3
    # - 文本生成: GPT-4o, GPT-4o-mini
```

#### stability.py - Stability AI 适配器

```python
class StabilityService(AIServiceBase):
    """Stability AI 适配器"""
    
    # 支持的功能:
    # - 图片生成: Stable Diffusion XL
    # - 不支持文本生成
```

#### content.py - AI 内容处理

```python
class ContentProcessor:
    """AI 内容处理器"""
    
    async def process(
        self,
        document: DocumentStructure,
        features: AIContentFeatures,
    ) -> DocumentStructure:
        """
        处理文档内容
        
        根据 features 配置执行:
        - 结构转换
        - 标题优化
        - 摘要生成
        - 文本简化
        - 演讲备注生成
        """

class ImageSuggester:
    """图片建议生成器"""
    
    async def suggest_images(
        self, document: DocumentStructure
    ) -> dict[int, str]:
        """为每个幻灯片生成图片建议"""
```

### 配置模块 (config)

#### settings.py - 配置管理

```python
class Settings(BaseSettings):
    """全局配置"""
    
    # 支持:
    # - YAML 配置文件
    # - 环境变量 (PPTPLUX_*)
    # - 嵌套配置 (PPTPLUX_AI_FEATURES__TITLE_OPTIMIZATION)

def load_config(config_path: Path | None = None) -> Settings:
    """加载配置"""

def create_conversion_config(...) -> ConversionConfig:
    """创建转换配置"""
```

---

## 数据模型

### 枚举类型

```python
class SlideLayoutType(str, Enum):
    """幻灯片布局类型"""
    TITLE = "title"
    TITLE_AND_CONTENT = "title_and_content"
    SECTION_HEADER = "section_header"
    TWO_CONTENT = "two_content"
    COMPARISON = "comparison"
    TITLE_ONLY = "title_only"
    BLANK = "blank"
    CONTENT_WITH_CAPTION = "content_with_caption"

class ContentType(str, Enum):
    """内容类型"""
    TEXT = "text"
    BULLET_LIST = "bullet_list"
    NUMBERED_LIST = "numbered_list"
    IMAGE = "image"
    TABLE = "table"
    CODE = "code"

class AIProviderType(str, Enum):
    """AI 提供商类型"""
    OPENAI = "openai"
    STABILITY = "stability"
    CUSTOM = "custom"
```

### 模型关系图

```
ConversionConfig
├── input_path: Path
├── output_path: Path
├── template_path: Path
├── ai_image_provider: AIProviderConfig
│   ├── provider: AIProviderType
│   ├── api_key: str
│   ├── api_base_url: str
│   └── model: str
├── ai_content_provider: AIProviderConfig
└── ai_features: AIContentFeatures
    ├── structure_transform: bool
    ├── title_optimization: bool
    ├── summary_generation: bool
    ├── text_simplification: bool
    ├── image_suggestion: bool
    └── speaker_notes: bool

DocumentStructure
├── title: str
├── author: str
├── sections: list[DocumentSection]
│   ├── title: str
│   ├── level: int
│   ├── content: str
│   └── subsections: list[DocumentSection]
└── all_slides: list[SlideContent]
    ├── title: str
    ├── layout: SlideLayoutType
    ├── content_type: ContentType
    ├── text: str
    ├── bullets: list[BulletItem]
    │   ├── text: str
    │   ├── level: int
    │   └── sub_items: list[BulletItem]
    ├── image: ImageInfo
    ├── speaker_notes: str
    └── order: int
```

---

## 扩展开发

### 添加新的 AI 提供商

1. 创建新的适配器类：

```python
# src/pptplux/ai/new_provider.py

from pptplux.ai.base import AIServiceBase, ImageGenerationResult
from pptplux.core.models import AIProviderConfig, AIProviderType

class NewProviderService(AIServiceBase):
    """新的 AI 提供商适配器"""
    
    def __init__(self, config: AIProviderConfig) -> None:
        super().__init__(config)
        # 初始化特定提供商的配置
    
    def _create_client(self) -> Any:
        """创建 API 客户端"""
        # 返回提供商的客户端
    
    async def generate_image(
        self, prompt: str, size: tuple[int, int], **kwargs
    ) -> ImageGenerationResult:
        """生成图片"""
        # 实现图片生成逻辑
    
    async def generate_text(
        self, prompt: str, system_prompt: str | None, **kwargs
    ) -> str:
        """生成文本"""
        # 实现文本生成逻辑
```

2. 注册到 `ai/__init__.py`：

```python
from pptplux.ai.new_provider import NewProviderService

def create_ai_service(config) -> AIServiceBase | None:
    if config.provider == AIProviderType.NEW_PROVIDER:
        return NewProviderService(config)
    # ...
```

3. 添加枚举值：

```python
# core/models.py
class AIProviderType(str, Enum):
    # ...
    NEW_PROVIDER = "new_provider"
```

### 添加新的幻灯片布局

1. 扩展布局类型：

```python
# core/models.py
class SlideLayoutType(str, Enum):
    # ...
    CUSTOM_LAYOUT = "custom_layout"
```

2. 更新生成器映射：

```python
# core/generator.py
def _get_layout_index(self, layout: SlideLayoutType) -> int:
    layout_map = {
        # ...
        SlideLayoutType.CUSTOM_LAYOUT: 8,
    }
```

### 自定义内容处理器

```python
from pptplux.ai.content import ContentProcessor, ProcessingContext

class CustomContentProcessor(ContentProcessor):
    """自定义内容处理器"""
    
    async def _custom_processing(
        self, context: ProcessingContext
    ) -> None:
        """自定义处理逻辑"""
        for slide in context.document.all_slides:
            # 自定义处理每个幻灯片
            pass
    
    async def process(
        self, document, features
    ) -> DocumentStructure:
        # 调用父类处理
        document = await super().process(document, features)
        
        # 添加自定义处理
        context = ProcessingContext(document, features, self.ai_service)
        await self._custom_processing(context)
        
        return document
```

---

## 测试指南

### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试文件
pytest tests/test_models.py

# 运行特定测试
pytest tests/test_models.py::TestSlideContent::test_slide_content_creation

# 显示覆盖率
pytest --cov=src/pptplux --cov-report=html
```

### 测试结构

```
tests/
├── conftest.py          # 共享 fixtures
├── test_models.py       # 数据模型测试
├── test_parser.py       # 解析器测试
├── test_generator.py    # 生成器测试
└── test_config.py       # 配置测试
```

### 编写测试

```python
import pytest
from pptplux.core.models import SlideContent

class TestMyFeature:
    """新功能测试"""
    
    def test_basic_case(self):
        """基本测试用例"""
        slide = SlideContent(title="Test")
        assert slide.title == "Test"
    
    def test_with_fixture(self, temp_dir):
        """使用 fixture"""
        # temp_dir 是一个 Path 对象
        pass
    
    @pytest.mark.asyncio
    async def test_async_operation(self):
        """异步测试"""
        result = await some_async_function()
        assert result is not None
```

### 代码覆盖率目标

| 模块 | 目标覆盖率 |
|------|-----------|
| core/models.py | > 95% |
| core/parser.py | > 80% |
| core/generator.py | > 80% |
| ai/*.py | > 70% |
| 其他 | > 60% |

---

## 发布流程

### 版本号规范

使用语义化版本：`MAJOR.MINOR.PATCH`

- **MAJOR**: 不兼容的 API 变更
- **MINOR**: 向后兼容的功能新增
- **PATCH**: 向后兼容的问题修复

### 发布检查清单

1. **代码质量**
   ```bash
   ruff check src/
   mypy src/
   pytest
   ```

2. **更新版本号**
   - `pyproject.toml` 中的 `version`
   - `src/pptplux/__init__.py` 中的 `__version__`

3. **更新文档**
   - `README.md` 版本历史
   - `CHANGELOG.md`

4. **创建标签**
   ```bash
   git tag -a v0.x.x -m "Release v0.x.x"
   git push origin v0.x.x
   ```

5. **发布到 PyPI**
   ```bash
   python -m build
   twine upload dist/*
   ```

---

## 贡献指南

### 开发环境设置

```bash
# 克隆仓库
git clone https://github.com/pptplux/pptplux.git
cd pptplux

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/macOS
# 或 venv\Scripts\activate  # Windows

# 安装开发依赖
pip install -e ".[dev]"
```

### 代码风格

- 使用 Ruff 进行代码格式化和检查
- 类型注解是必需的
- 遵循 PEP 8 规范

### 提交信息规范

```
<type>(<scope>): <description>

[optional body]
[optional footer]

类型:
- feat: 新功能
- fix: 问题修复
- docs: 文档更新
- refactor: 代码重构
- test: 测试相关
- chore: 构建/工具相关
```

示例：
```
feat(ai): add support for Claude API

Add Claude API as an AI provider option for text generation.

Closes #123
```

### Pull Request 流程

1. Fork 仓库
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

### PR 检查清单

- [ ] 代码通过 ruff 检查
- [ ] 类型注解完整
- [ ] 测试覆盖率不降低
- [ ] 文档已更新
- [ ] 提交信息符合规范

---

**PPT PLUX 开发团队**
