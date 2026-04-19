# PPTXFlow 文档

> 人机协作 PPT 构建工具

---

## 文档索引

| 文档 | 说明 |
|------|------|
| [README.md](../README.md) | 项目概述和快速开始 |
| [project-structure.md](./project-structure.md) | 项目结构和模块说明 |
| [workflow.md](./workflow.md) | 工作流详细说明 |
| [cli-reference.md](./cli-reference.md) | CLI 命令完整参考 |
| [configuration.md](./configuration.md) | 配置系统详细指南 |

---

## 快速链接

### 入门

1. [安装](../README.md#安装)
2. [快速开始](../README.md#快速开始)
3. [CLI 命令](./cli-reference.md)

### 开发

1. [项目结构](./project-structure.md)
2. [工作流引擎](./workflow.md)
3. [扩展指南](./project-structure.md#扩展指南)

### 配置

1. [配置文件位置](./configuration.md#配置文件位置)
2. [完整配置示例](./configuration.md#完整配置示例)
3. [环境变量](./configuration.md#环境变量映射)

---

## 核心概念

### 人主导，AI 辅助

```
人提供文档 → AI 提取大纲 → 人审核 → AI 规划 → 人审核 → 
AI 构建 → AI 审核 → 人确认 → 完成
```

### 工作目录模式

```
project/
├── docx/      # Word 文档（人提供）
├── picture/   # 图片素材（人提供）
└── output/    # 生成的 PPT（AI 输出）
```

### 多 AI 审核

```
审核官 1 (GPT-4o) ─┐
审核官 2 (Claude) ─┼→ 综合评分 → 人确认
审核官 3 (本地)   ─┘
```

---

## 版本信息

- **版本**: 0.1.0
- **Python**: >= 3.10
- **许可**: MIT
