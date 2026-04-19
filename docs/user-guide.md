# PPT PLUX 使用指南

> Word 文档智能转 PowerPoint 工具

---

## 目录

1. [简介](#简介)
2. [快速开始](#快速开始)
3. [安装](#安装)
4. [命令行使用](#命令行使用)
5. [Python API](#python-api)
6. [配置详解](#配置详解)
7. [AI 功能](#ai-功能)
8. [模板系统](#模板系统)
9. [高级用法](#高级用法)
10. [常见问题](#常见问题)
11. [故障排除](#故障排除)

---

## 简介

PPT PLUX 是一个将 Word 文档（.docx）自动转换为 PowerPoint 演示文稿（.pptx）的工具。它具备以下核心能力：

### 核心功能

| 功能 | 描述 |
|------|------|
| **文档解析** | 自动识别 Word 文档中的标题层级、段落、列表结构 |
| **智能转换** | 根据文档结构自动生成幻灯片，支持多种布局 |
| **AI 图片生成** | 集成 OpenAI DALL-E、Stable Diffusion 等模型生成配图 |
| **AI 内容优化** | 标题优化、摘要生成、文本简化、演讲备注生成 |
| **模板支持** | 支持自定义 PPT 模板，保持品牌一致性 |
| **批量处理** | 一次转换多个文档 |

### 适用场景

- 📊 **商业汇报**：快速将 Word 报告转换为演示文稿
- 📚 **教学课件**：将教案自动转换为课件
- 📝 **技术文档**：将技术文档转换为培训材料
- 🎯 **营销材料**：批量生成产品介绍 PPT

---

## 快速开始

### 最简单的使用方式

```bash
# 转换单个文档
pptplux convert 报告.docx

# 输出：生成 报告.pptx
```

### 指定输出路径

```bash
pptplux convert 报告.docx -o 演示文稿.pptx
```

### 使用模板

```bash
pptplux convert 报告.docx -t 公司模板.pptx -o 输出.pptx
```

### 批量转换

```bash
# 转换当前目录下所有 docx 文件
pptplux convert *.docx -o ./输出目录/
```

---

## 安装

### 系统要求

- Python 3.10 或更高版本
- Windows / macOS / Linux

### 使用 pip 安装

```bash
pip install pptplux
```

### 从源码安装

```bash
git clone https://github.com/pptplux/pptplux.git
cd pptplux
pip install -e .
```

### 开发模式安装

```bash
pip install -e ".[dev]"
```

### 验证安装

```bash
pptplux info
```

输出示例：
```
PPT PLUX System Information

Version: 0.1.0
Python: 3.10.5

Dependencies:
  ✓ python-docx: 1.1.0
  ✓ python-pptx: 0.6.23
  ✓ typer: 0.9.0
  ✓ pydantic: 2.5.0
  ✓ httpx: 0.25.0
  ✓ PIL: 10.0.0

Config file: not found (using defaults)
```

---

## 命令行使用

### 全局选项

```bash
pptplux [选项] <命令>

选项:
  -v, --version  显示版本号
  --help         显示帮助信息
```

### convert 命令

转换 Word 文档为 PowerPoint。

```bash
pptplux convert <输入文件> [选项]

参数:
  输入文件        Word 文档路径，支持通配符 *.docx

选项:
  -o, --output PATH      输出文件或目录路径
  -t, --template PATH    PPT 模板文件路径
  -c, --config PATH      配置文件路径
  
  # AI 相关选项
  --ai-image-key TEXT    AI 图片生成 API 密钥
  --ai-content-key TEXT  AI 内容处理 API 密钥
  
  # 功能开关
  --title-optimize       使用 AI 优化标题
  --summary              生成长文本摘要
  --simplify             将长文本转换为要点
  --speaker-notes        生成演讲备注
  --no-title-slide       不生成标题页
  
  # 其他选项
  --max-slides INT       最大幻灯片数量
  --verbose              显示详细输出
```

#### 示例

```bash
# 基本转换
pptplux convert 文档.docx

# 指定输出路径
pptplux convert 文档.docx -o 输出/演示.pptx

# 使用模板并开启 AI 功能
pptplux convert 文档.docx \
  -t 模板.pptx \
  --ai-content-key sk-xxx \
  --title-optimize \
  --speaker-notes

# 批量转换
pptplux convert *.docx -o ./ppt输出/

# 限制幻灯片数量
pptplux convert 长文档.docx --max-slides 20
```

### config 命令

管理配置文件。

```bash
pptplux config [选项]

选项:
  --show        显示当前配置
  --generate    生成示例配置文件
  -o, --output  配置文件输出路径
```

#### 示例

```bash
# 查看当前配置
pptplux config --show

# 生成配置文件模板
pptplux config --generate

# 指定配置文件路径
pptplux config --generate -o ./config/pptplux.yaml
```

### info 命令

显示系统信息和依赖状态。

```bash
pptplux info
```

---

## Python API

### 基本使用

```python
from pptplux import generate_ppt

# 简单转换
result = generate_ppt("输入.docx", "输出.pptx")

if result.success:
    print(f"成功生成 {result.slides_count} 张幻灯片")
    print(f"保存至: {result.output_path}")
else:
    print(f"转换失败: {result.errors}")
```

### 使用配置对象

```python
from pptplux import generate_ppt, ConversionConfig

config = ConversionConfig(
    input_path="报告.docx",
    output_path="演示.pptx",
    generate_title_slide=True,
    max_slides=30,
)

result = generate_ppt(config=config)
```

### 异步 API

```python
import asyncio
from pptplux import generate_ppt_async

async def main():
    result = await generate_ppt_async("文档.docx", "输出.pptx")
    print(f"完成: {result.output_path}")

asyncio.run(main())
```

### 核心数据模型

#### SlideContent - 幻灯片内容

```python
from pptplux import SlideContent, SlideLayoutType, ContentType, BulletItem

slide = SlideContent(
    title="产品介绍",
    layout=SlideLayoutType.TITLE_AND_CONTENT,
    content_type=ContentType.BULLET_LIST,
    bullets=[
        BulletItem(text="特性一：高性能"),
        BulletItem(text="特性二：易使用"),
        BulletItem(text="特性三：低成本", level=1),  # 嵌套要点
    ],
    speaker_notes="这里重点强调成本优势",
)
```

#### DocumentStructure - 文档结构

```python
from pptplux import DocumentStructure, DocumentSection

doc = DocumentStructure(
    title="年度报告",
    author="张三",
    sections=[
        DocumentSection(title="概述", level=1, content="..."),
        DocumentSection(title="详细分析", level=2, content="..."),
    ],
    all_slides=[slide1, slide2, slide3],
)
```

#### ConversionConfig - 转换配置

```python
from pptplux import ConversionConfig, AIProviderConfig, AIProviderType

config = ConversionConfig(
    input_path="文档.docx",
    output_path="输出.pptx",
    template_path="模板.pptx",
    
    # AI 配置
    ai_image_provider=AIProviderConfig(
        provider=AIProviderType.OPENAI,
        api_key="sk-xxx",
        model="dall-e-3",
    ),
    
    # 输出选项
    generate_title_slide=True,
    max_slides=50,
    image_size=(1024, 768),
)
```

### 完整示例

```python
from pathlib import Path
from pptplux import (
    generate_ppt,
    ConversionConfig,
    ConversionResult,
    AIProviderConfig,
    AIProviderType,
    AIContentFeatures,
)

def convert_with_ai():
    """使用 AI 功能转换文档"""
    
    # 配置 AI 提供商
    ai_config = AIProviderConfig(
        provider=AIProviderType.OPENAI,
        api_key="sk-your-api-key",
        model="gpt-4o-mini",
    )
    
    # 配置 AI 功能
    features = AIContentFeatures(
        structure_transform=True,
        title_optimization=True,
        summary_generation=True,
        text_simplification=True,
        speaker_notes=True,
    )
    
    # 创建转换配置
    config = ConversionConfig(
        input_path="年度报告.docx",
        output_path="年度报告演示.pptx",
        ai_content_provider=ai_config,
        ai_features=features,
    )
    
    # 执行转换
    result = generate_ppt(config=config)
    
    return result

if __name__ == "__main__":
    result = convert_with_ai()
    
    if result.success:
        print(f"✓ 转换成功")
        print(f"  幻灯片数量: {result.slides_count}")
        print(f"  AI 生成图片: {result.images_generated}")
        print(f"  处理时间: {result.processing_time:.2f}秒")
    else:
        print(f"✗ 转换失败: {result.errors}")
```

---

## 配置详解

### 配置文件位置

PPT PLUX 按以下顺序查找配置文件：

1. `./pptplux.yaml` - 当前目录
2. `./pptplux.yml` - 当前目录
3. `./config/pptplux.yaml` - config 子目录
4. `~/.config/pptplux/config.yaml` - 用户配置目录
5. `/etc/pptplux/config.yaml` - 系统配置目录

### 配置优先级

```
命令行参数 > 环境变量 > 配置文件 > 默认值
```

### 完整配置示例

```yaml
# pptplux.yaml - PPT PLUX 配置文件

# ============================================
# AI 图片生成设置
# ============================================
ai_image_provider: openai        # 提供商: openai, stability, custom
ai_image_api_key: null           # API 密钥（建议使用环境变量）
ai_image_api_base: null          # 自定义 API 端点（用于代理）
ai_image_model: dall-e-3         # 模型名称

# ============================================
# AI 内容处理设置
# ============================================
ai_content_provider: openai
ai_content_api_key: null
ai_content_api_base: null
ai_content_model: gpt-4o-mini

# ============================================
# AI 功能开关
# ============================================
ai_features:
  structure_transform: true      # 结构转换（将文档结构转为幻灯片）
  title_optimization: false      # 标题优化（AI 改写标题）
  summary_generation: false      # 摘要生成（长文本摘要）
  text_simplification: false     # 文本简化（转为要点）
  image_suggestion: true         # 图片建议（推荐配图）
  speaker_notes: false           # 演讲备注生成

# ============================================
# 默认路径
# ============================================
default_template: null           # 默认模板路径
output_directory: null           # 默认输出目录

# ============================================
# 输出设置
# ============================================
generate_title_slide: true       # 生成标题页
max_slides: null                 # 最大幻灯片数量（null = 不限制）
image_size: [800, 600]           # 默认图片尺寸 [宽, 高]
continue_on_error: true          # 出错时继续处理
```

### 环境变量

所有配置项都可以通过环境变量设置，格式为 `PPTPLUX_<大写键名>`：

```bash
# API 密钥
export PPTPLUX_AI_IMAGE_API_KEY="sk-xxx"
export PPTPLUX_AI_CONTENT_API_KEY="sk-xxx"

# 模型选择
export PPTPLUX_AI_IMAGE_MODEL="dall-e-3"
export PPTPLUX_AI_CONTENT_MODEL="gpt-4o-mini"

# 输出设置
export PPTPLUX_GENERATE_TITLE_SLIDE="true"
export PPTPLUX_MAX_SLIDES="50"
```

嵌套配置使用 `__` 分隔：

```bash
export PPTPLUX_AI_FEATURES__TITLE_OPTIMIZATION="true"
export PPTPLUX_AI_FEATURES__SPEAKER_NOTES="true"
```

---

## AI 功能

### 支持的 AI 提供商

| 提供商 | 图片生成 | 文本处理 | 说明 |
|--------|----------|----------|------|
| OpenAI | ✓ DALL-E | ✓ GPT | 推荐，功能最全 |
| Stability AI | ✓ Stable Diffusion | ✗ | 图片质量高 |
| Custom | ✓ | ✓ | 自定义 OpenAI 兼容端点 |

### OpenAI 配置

```yaml
ai_image_provider: openai
ai_image_api_key: sk-xxx        # 或设置环境变量
ai_image_model: dall-e-3        # dall-e-3, dall-e-2

ai_content_provider: openai
ai_content_api_key: sk-xxx
ai_content_model: gpt-4o-mini   # gpt-4o, gpt-4o-mini
```

### Stability AI 配置

```yaml
ai_image_provider: stability
ai_image_api_key: sk-xxx
ai_image_model: stable-diffusion-xl-1024-v1-0
```

支持的模型：
- `stable-diffusion-xl-1024-v1-0` - SDXL（推荐）
- `stable-image-core`
- `stable-image-ultra`

### 自定义端点

用于兼容 OpenAI API 的服务（如 Azure OpenAI、本地部署）：

```yaml
ai_image_provider: openai
ai_image_api_base: https://your-endpoint.openai.azure.com/
ai_image_api_key: your-key
ai_image_model: dall-e-3
```

### AI 功能详解

#### 1. 结构转换 (structure_transform)

将 Word 文档的标题层级自动转换为幻灯片结构。

```
Word 文档              →    PPT 结构
─────────────────          ─────────────────
标题 1                 →    幻灯片 1 (标题页)
  段落内容                  - 内容作为要点

标题 2                 →    幻灯片 2 (内容页)
  段落1                     - 要点 1
  段落2                     - 要点 2
```

#### 2. 标题优化 (title_optimization)

使用 AI 改写幻灯片标题，使其更有冲击力。

```
原标题: "产品功能介绍"
AI优化: "三大核心功能，重新定义效率"
```

#### 3. 摘要生成 (summary_generation)

将长文本自动生成简短摘要。

```
原文: (300字段落)
摘要: (2-3句话概括核心内容)
```

#### 4. 文本简化 (text_simplification)

将长段落转换为清晰的要点列表。

```
原文: 我们的产品具有高性能特点，采用最新的技术架构，
      支持大规模并发，响应时间低于100毫秒...

简化为:
• 高性能架构，支持大规模并发
• 响应时间低于100毫秒
• 采用最新技术栈
```

#### 5. 图片建议 (image_suggestion)

根据内容推荐合适的配图描述。

```
内容: "市场份额持续增长"
建议: "上升趋势的柱状图，蓝色商务风格"
```

#### 6. 演讲备注 (speaker_notes)

为每张幻灯片生成演讲提示。

```
幻灯片标题: "市场分析"
演讲备注: "强调同比增长率，这是今年最大的亮点。
           预计2分钟后进入下一环节。"
```

---

## 模板系统

### 使用自定义模板

```bash
pptplux convert 文档.docx -t 我的模板.pptx
```

### 模板要求

1. **格式**: `.pptx` 文件
2. **布局**: 包含标准幻灯片布局（标题、内容等）
3. **样式**: 模板中的主题、字体、颜色将被应用

### 模板布局识别

PPT PLUX 会自动匹配模板中的布局：

| 布局类型 | 用途 | 自动匹配关键词 |
|----------|------|----------------|
| Title | 标题页 | "Title Slide", "标题" |
| Title and Content | 内容页 | "Title and Content", "内容" |
| Section Header | 章节页 | "Section", "章节" |
| Two Content | 双栏 | "Two Column", "双栏" |
| Blank | 空白 | "Blank", "空白" |

### 创建模板建议

1. 使用 PowerPoint 或 Keynote 创建模板
2. 确保包含以下母版页：
   - 标题幻灯片母版
   - 内容幻灯片母版
   - 章节幻灯片母版（可选）
3. 设置主题颜色和字体
4. 保存为 `.pptx` 格式

---

## 高级用法

### 批量处理脚本

```python
from pathlib import Path
from pptplux import generate_ppt, ConversionConfig

def batch_convert(input_dir: Path, output_dir: Path):
    """批量转换目录中的所有 Word 文档"""
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    for docx_file in input_dir.glob("*.docx"):
        output_path = output_dir / docx_file.with_suffix(".pptx").name
        
        result = generate_ppt(
            input_path=docx_file,
            output_path=output_path,
        )
        
        if result.success:
            print(f"✓ {docx_file.name} → {output_path.name}")
        else:
            print(f"✗ {docx_file.name}: {result.errors}")

# 使用
batch_convert(
    input_dir=Path("./文档/"),
    output_dir=Path("./演示文稿/"),
)
```

### 自定义处理流水线

```python
from pptplux.core import WordParser, DocumentStructure
from pptplux.core.generator import PPTGenerator
from pptplux.core.models import ConversionConfig

def custom_pipeline():
    """自定义处理流水线"""
    
    # 1. 解析文档
    parser = WordParser()
    document = parser.parse(Path("文档.docx"))
    
    # 2. 自定义处理（修改文档结构）
    for slide in document.all_slides:
        # 添加自定义前缀
        slide.title = f"【{slide.title}】"
    
    # 3. 生成 PPT
    config = ConversionConfig(input_path=Path("文档.docx"))
    generator = PPTGenerator(config)
    output_path = generator.generate(document)
    
    return output_path
```

### 集成到 Web 服务

```python
from fastapi import FastAPI, UploadFile, File
from pptplux import generate_ppt, ConversionResult
import tempfile

app = FastAPI()

@app.post("/convert")
async def convert_document(file: UploadFile = File(...)):
    """API 端点：上传 Word 返回 PPT"""
    
    # 保存上传文件
    with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name
    
    # 转换
    result = generate_ppt(tmp_path)
    
    if result.success:
        return {
            "success": True,
            "slides": result.slides_count,
            "download_url": f"/download/{result.output_path.name}"
        }
    else:
        return {"success": False, "errors": result.errors}
```

---

## 常见问题

### Q: 为什么转换后格式不对？

A: 可能的原因：
1. Word 文档没有使用标准标题样式（标题1、标题2等）
2. 模板缺少对应的布局
3. 文档结构过于复杂

**解决方案**：
- 在 Word 中使用内置标题样式
- 检查模板是否包含必要的布局
- 使用 `--verbose` 查看详细处理信息

### Q: AI 功能需要多少费用？

A: 取决于使用的 AI 服务：
- **OpenAI GPT-4o-mini**: 约 $0.15/1M tokens
- **OpenAI DALL-E 3**: 约 $0.04/张图片
- **Stability AI**: 约 $0.02/张图片

典型文档（10页）处理成本约 $0.05-0.20。

### Q: 支持哪些 Word 文档版本？

A: 支持 `.docx` 格式（Word 2007 及更高版本）。不支持旧版 `.doc` 格式。

### Q: 可以转换 PDF 或 Markdown 吗？

A: 当前版本仅支持 `.docx` 格式。Markdown 和 PDF 支持计划在后续版本中添加。

### Q: 生成的 PPT 可以进一步编辑吗？

A: 可以。生成的 `.pptx` 文件完全兼容 PowerPoint、Keynote、Google Slides 等工具，可以自由编辑。

### Q: 如何处理大文档？

A: 大文档处理建议：
1. 使用 `--max-slides` 限制输出数量
2. 在文档中明确划分章节
3. 考虑拆分文档分批处理

---

## 故障排除

### 错误：ModuleNotFoundError: No module named 'pptplux'

**解决方案**：
```bash
pip install pptplux
# 或
pip install -e .
```

### 错误：FileNotFoundError: Input file not found

**解决方案**：检查文件路径是否正确，确保使用绝对路径或相对于当前目录的正确路径。

### 错误：API key not found

**解决方案**：
```bash
# 设置环境变量
export PPTPLUX_AI_IMAGE_API_KEY="your-key"
export PPTPLUX_AI_CONTENT_API_KEY="your-key"

# 或在配置文件中设置
# pptplux.yaml
ai_image_api_key: "your-key"
```

### 错误：Template not found

**解决方案**：确保模板文件路径正确，且文件格式为 `.pptx`。

### 转换速度慢

**可能原因**：
1. 文档过大（超过50页）
2. 开启了多个 AI 功能
3. 网络延迟（AI API 调用）

**优化建议**：
1. 只开启必要的 AI 功能
2. 使用 `--no-title-slide` 跳过标题页
3. 检查网络连接

### 生成的 PPT 显示异常

**解决方案**：
1. 尝试使用不同的模板
2. 检查 Word 文档中的特殊字符
3. 确保使用最新版本的 python-pptx

---

## 获取帮助

- **文档**: https://github.com/pptplux/pptplux#readme
- **问题反馈**: https://github.com/pptplux/pptplux/issues
- **邮箱**: support@pptplux.dev

---

## 版本历史

### v0.1.0 (2026-04-19)

- 初始版本发布
- 支持 Word 文档解析和 PPT 生成
- 集成 OpenAI 和 Stability AI
- CLI 和 Python API
- 批量处理支持
- 模板系统

---

**PPT PLUX** - 让演示文稿制作更简单 🚀
