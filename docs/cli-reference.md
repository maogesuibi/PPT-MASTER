# CLI 命令参考

> PPTXFlow 命令行工具完整参考

---

## 全局选项

```
pptxflow [OPTIONS] COMMAND [ARGS]

选项:
  --version, -v    显示版本号
  --help           显示帮助信息
  --install-completion  安装自动补全
  --show-completion     显示自动补全脚本
```

---

## init 命令

创建新的 PPTXFlow 项目。

### 语法

```
pptxflow init <NAME> [OPTIONS]
```

### 参数

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `NAME` | str | 是 | 项目名称 |

### 选项

| 选项 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `--path`, `-p` | Path | 当前目录 | 父目录路径 |

### 示例

```bash
# 在当前目录创建项目
pptxflow init my-presentation

# 在指定目录创建项目
pptxflow init my-presentation --path ~/projects

# 创建带空格的项目名
pptxflow init "My Presentation"
```

### 输出

创建以下目录结构：

```
<NAME>/
├── docx/      # Word 文档目录
├── picture/   # 图片素材目录
└── output/    # PPT 输出目录
```

### 错误码

| 退出码 | 说明 |
|--------|------|
| 0 | 成功 |
| 1 | 目录已存在 |

---

## build 命令

构建 PPT（交互式工作流）。

### 语法

```
pptxflow build [PROJECT_PATH] [OPTIONS]
```

### 参数

| 参数 | 类型 | 必需 | 默认值 | 说明 |
|------|------|------|--------|------|
| `PROJECT_PATH` | Path | 否 | 当前目录 | 项目目录路径 |

### 选项

| 选项 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `--config`, `-c` | Path | None | 配置文件路径 |
| `--provider` | str | None | 指定 AI 提供商 |
| `--auto` | bool | False | 自动确认所有提示 |
| `--verbose` | bool | False | 详细输出 |

### 示例

```bash
# 在当前目录构建（需要 docx/ 中有文档）
pptxflow build

# 指定项目目录
pptxflow build ./my-presentation

# 使用特定配置
pptxflow build --config ./pptxflow.yaml

# 指定 AI 提供商
pptxflow build --provider claude

# 自动化模式（跳过确认）
pptxflow build --auto

# 详细输出
pptxflow build --verbose

# 组合选项
pptxflow build ./my-project --provider openai --verbose
```

### 交互流程

1. **选择 AI 提供商**（如果未指定）
2. **加载文档**
   - 单文档：自动选择
   - 多文档：用户选择
3. **审核大纲**
4. **审核结构规划**
5. **处理缺失资源**
6. **构建 PPT**
7. **AI 审核**
8. **用户确认**

### 输出

生成的 PPT 文件保存到 `output/` 目录。

### 错误码

| 退出码 | 说明 |
|--------|------|
| 0 | 成功 |
| 1 | 构建失败 / 未找到文档 |

---

## config 命令

管理 PPTXFlow 配置。

### 语法

```
pptxflow config [OPTIONS]
```

### 选项

| 选项 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `--show` | bool | False | 显示当前配置 |
| `--generate`, `-g` | bool | False | 生成示例配置文件 |
| `--output`, `-o` | Path | None | 输出路径 |

### 示例

```bash
# 显示当前配置
pptxflow config --show

# 生成默认配置到 ~/.pptxflow/config.yaml
pptxflow config --generate

# 生成配置到指定位置
pptxflow config --generate -o ./pptxflow.yaml

# 生成到项目目录
pptxflow config --generate -o ./my-project/pptxflow.yaml
```

### 配置文件搜索顺序

1. `./pptxflow.yaml`
2. `./pptxflow.yml`
3. `~/.config/pptxflow/config.yaml`
4. `~/.pptxflow/config.yaml`

---

## status 命令

显示项目状态。

### 语法

```
pptxflow status [PROJECT_PATH]
```

### 参数

| 参数 | 类型 | 必需 | 默认值 | 说明 |
|------|------|------|--------|------|
| `PROJECT_PATH` | Path | 否 | 当前目录 | 项目目录路径 |

### 示例

```bash
# 显示当前目录项目状态
pptxflow status

# 显示指定项目状态
pptxflow status ./my-presentation
```

### 输出内容

- **Documents 表格**: 文档名称、文件大小
- **Images 表格**: 图片名称、文件类型
- **Config 路径**: 使用的配置文件

---

## review 命令

对现有 PPT 文件进行 AI 审核。

### 语法

```
pptxflow review <PPT_PATH> [OPTIONS]
```

### 参数

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `PPT_PATH` | Path | 是 | PPT 文件路径 |

### 选项

| 选项 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `--config`, `-c` | Path | None | 配置文件路径 |

### 示例

```bash
# 审核单个 PPT
pptxflow review ./output/presentation.pptx

# 使用指定配置审核
pptxflow review ./output/presentation.pptx --config ./pptxflow.yaml
```

### 输出

审核报告包含：
- 各审核官的评分
- 优点列表
- 改进建议
- 综合评分

---

## 自动补全

### 安装自动补全

```bash
# Bash
pptxflow --install-completion bash

# Zsh
pptxflow --install-completion zsh

# Fish
pptxflow --install-completion fish

# PowerShell
pptxflow --install-completion powershell
```

### 显示补全脚本

```bash
pptxflow --show-completion bash
```

---

## 环境变量

| 变量 | 说明 |
|------|------|
| `PPTXFLOW_DEFAULT_PROVIDER` | 默认 AI 提供商 |
| `OPENAI_API_KEY` | OpenAI API 密钥 |
| `ANTHROPIC_API_KEY` | Anthropic API 密钥 |
| `PPTXFLOW_AI_IMAGE_API_KEY` | 图片生成 API 密钥 |
| `PPTXFLOW_AI_CONTENT_API_KEY` | 内容处理 API 密钥 |

---

## 退出码

| 码 | 说明 |
|----|------|
| 0 | 成功 |
| 1 | 一般错误 |
| 2 | 配置错误 |
| 130 | 用户中断 (Ctrl+C) |

---

## 使用示例

### 完整工作流

```bash
# 1. 创建项目
pptxflow init quarterly-report

# 2. 进入项目
cd quarterly-report

# 3. 添加文档和图片
cp ~/Documents/Q4-Report.docx docx/
cp ~/Images/*.png picture/

# 4. 生成配置（首次使用）
pptxflow config --generate

# 5. 编辑配置（添加 API 密钥）
vim ~/.pptxflow/config.yaml

# 6. 检查状态
pptxflow status

# 7. 构建
pptxflow build

# 8. 查看输出
ls output/
```

### 自动化脚本

```bash
#!/bin/bash
# automated-build.sh

PROJECT_NAME=$1

# 创建项目
pptxflow init "$PROJECT_NAME"

# 复制文档
cp /source/*.docx "$PROJECT_NAME/docx/"
cp /source/*.png "$PROJECT_NAME/picture/"

# 自动构建
pptxflow build "$PROJECT_NAME" --auto --provider openai

# 检查结果
if [ $? -eq 0 ]; then
    echo "Build successful!"
    cp "$PROJECT_NAME/output/"*.pptx /destination/
else
    echo "Build failed!"
    exit 1
fi
```

### CI/CD 集成

```yaml
# .github/workflows/build-ppt.yml
name: Build PPT

on:
  push:
    paths:
      - 'docs/**'

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      
      - name: Install pptxflow
        run: pip install pptxflow
      
      - name: Build PPT
        env:
          OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
        run: |
          pptxflow build ./docs --auto
          
      - name: Upload artifact
        uses: actions/upload-artifact@v3
        with:
          name: presentation
          path: docs/output/*.pptx
```

---

## 故障排除

### 常见问题

#### 1. 找不到文档

```
Error: No documents found
```

**解决方案**: 确保 `docx/` 目录中有 `.docx` 文件。

```bash
ls docx/
# 应该看到 .docx 文件
```

#### 2. 配置文件未找到

```
Config: (using defaults)
```

**解决方案**: 生成配置文件。

```bash
pptxflow config --generate
```

#### 3. API 密钥无效

```
Error: API call failed: 401 Unauthorized
```

**解决方案**: 检查 API 密钥配置。

```bash
# 检查环境变量
echo $OPENAI_API_KEY

# 或在配置文件中设置
vim ~/.pptxflow/config.yaml
```

#### 4. 图片匹配失败

```
Warning: Image not found for slide 3
```

**解决方案**: 确保图片文件名包含关键词。

```bash
# 如果建议是 "架构图"，图片名应包含 "架构" 或 "arch"
picture/architecture-diagram.png  # OK
picture/架构图.png                 # OK
picture/image1.png                # 不会被匹配
```

---

## 调试模式

启用详细输出：

```bash
pptxflow build --verbose
```

输出包含：
- 步骤执行详情
- API 调用信息
- 性能统计
