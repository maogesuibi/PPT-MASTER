# PPT 生成流程搭建

## Goal

搭建一个自动化 PPT 生成流程：用户输入资料（文本/Markdown/结构化数据），系统自动生成美观的 PPT 文件。项目计划开源到 GitHub。

## What I already know

- 这是一个全新的 Git 项目，目前只有 Trellis 框架结构
- 项目名称暗示：PPT PLUX（可能是 PPT Plus）
- 用户计划开源到 GitHub
- **输入格式：Word 文档（.docx）**
- **配图需求：用户不一定提供图片，需要 AI 图片生成能力**

## Assumptions (temporary)

- 使用 Python 作为主要开发语言（python-pptx 生成 PPT，python-docx 读取 Word）
- 输出格式：PPTX 文件
- 需要集成 AI 图片生成 API（如 DALL-E、Midjourney、Stable Diffusion）

## Open Questions

1. ~~**输入格式**：~~ → **Word 文档**
2. ~~**交互方式**：~~ → **CLI + Python 库**
3. ~~**AI 图片生成**：~~ → **多模型支持，用户自定义 API endpoint 和 Key**
4. ~~**PPT 风格**：~~ → **支持用户上传自定义模板，无模板时 AI 生成样式**
5. ~~**内容处理**：~~ → **可配置 AI 功能模块**

## All Core Questions Resolved ✓

## Requirements (evolving)

- 用户输入 Word 文档 → 系统生成 PPTX 文件
- 输出标准 PPTX 格式
- 代码开源到 GitHub
- **提供 CLI 命令行工具**
- **提供 Python 库供开发者集成**
- **AI 图片生成：多模型支持，用户自定义 API endpoint 和 Key（支持 OpenAI、Stable Diffusion 等）**
- **PPT 样式：支持用户上传自定义模板；无模板时 AI 自动生成样式风格**
- **AI 内容处理：可配置功能模块**
  - 结构转换（按标题层级拆分幻灯片）
  - 内容优化（标题优化、摘要生成、长文本精简）
  - 配图建议（根据内容推荐图片）
  - 演讲备注生成
  - 用户可选择开启/关闭各项功能
- **批量处理：支持一次转换多个 Word 文档**

## Acceptance Criteria (evolving)

- [ ] CLI 命令 `pptplux input.docx -o output.pptx` 可生成 PPT
- [ ] CLI 支持批量处理 `pptplux *.docx -o ./output/`
- [ ] Python 库可调用 `from pptplux import generate_ppt`
- [ ] 支持用户上传自定义 PPT 模板
- [ ] 无模板时 AI 自动生成样式
- [ ] AI 图片生成支持多模型（OpenAI、Stable Diffusion 等）
- [ ] 用户可配置 API endpoint 和 Key
- [ ] AI 内容处理功能可独立开关
- [ ] 生成的 PPT 可用 PowerPoint/Keynote 正常打开
- [ ] README 文档完整，包含使用示例

## Definition of Done (team quality bar)

- 代码有单元测试覆盖
- 有 README 文档和使用示例
- 有配置文件示例（config.yaml.example）
- 代码通过 lint/typecheck
- MIT 或 Apache 2.0 开源许可证

## Out of Scope (explicit)

- Markdown/PDF/纯文本输入（仅支持 Word .docx）
- 多人协作功能
- 云端 SaaS 部署
- 模板市场/分享功能
- 离线模式（MVP 阶段依赖 AI 服务）

## Future Considerations (post-MVP)

- 多输入格式支持（Markdown、PDF、纯文本）
- 离线/纯本地模式
- 协作功能与版本管理
- 模板市场
- 云端 SaaS 部署

## Technical Notes

### 技术栈选型

| 组件 | 技术方案 | 说明 |
|------|----------|------|
| 语言 | Python 3.10+ | 生态成熟，适合开源项目 |
| Word 解析 | python-docx | 读取 .docx 文件 |
| PPT 生成 | python-pptx | 生成 .pptx 文件 |
| CLI 框架 | Click / Typer | 现代化 CLI 库 |
| 配置管理 | Pydantic + YAML | 类型安全的配置 |
| AI 调用 | httpx / openai SDK | 支持多模型 API |
| 图片处理 | Pillow | 图片格式转换 |

### 项目结构（初步）

```
pptplux/
├── pptplux/
│   ├── __init__.py
│   ├── cli.py           # CLI 入口
│   ├── core/
│   │   ├── parser.py    # Word 文档解析
│   │   ├── generator.py # PPT 生成
│   │   └── batch.py     # 批量处理
│   ├── ai/
│   │   ├── base.py      # AI 服务基类
│   │   ├── openai_.py   # OpenAI 适配
│   │   ├── stability.py # Stable Diffusion 适配
│   │   └── content.py   # 内容处理 AI
│   ├── templates/
│   │   ├── base.py      # 模板管理
│   │   └── ai_style.py  # AI 生成样式
│   └── config.py        # 配置管理
├── tests/
├── docs/
├── pyproject.toml
└── README.md
```

### 约束

- 开源项目需要考虑：许可证、文档质量、易用性
- AI API 调用需要处理限流、超时、失败重试
- 大文档需要考虑分块处理
