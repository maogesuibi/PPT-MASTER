# 工作流详细说明

> PPTXFlow 工作流引擎的设计和实现

---

## 概述

PPTXFlow 使用状态机模式管理工作流，确保每个步骤都有明确的输入、输出和转换条件。

---

## 状态定义

```python
class WorkflowState(Enum):
    # 初始化阶段
    INIT = auto()              # 初始状态
    
    # 配置阶段
    SELECT_AI = auto()         # 选择 AI 提供商
    
    # 文档处理阶段
    LOAD_DOC = auto()          # 加载文档
    EXTRACT_OUTLINE = auto()   # 提取大纲
    REVIEW_OUTLINE = auto()    # 用户审核大纲
    
    # 规划阶段
    PLAN_STRUCTURE = auto()    # 规划 PPT 结构
    REVIEW_PLAN = auto()       # 用户审核规划
    CHECK_RESOURCES = auto()   # 检查资源是否充足
    
    # 扩展阶段（可选）
    REQUEST_PERMISSION = auto() # 请求用户授权
    AI_EXPAND = auto()          # AI 扩展内容
    
    # 构建阶段
    BUILD_PPT = auto()         # 构建 PPT
    
    # 审核阶段
    AI_REVIEW = auto()         # AI 审核
    USER_CONFIRM = auto()      # 用户最终确认
    
    # 终态
    COMPLETE = auto()          # 完成
    ERROR = auto()             # 错误
```

---

## 状态转换图

```
                    ┌─────────┐
                    │  INIT   │
                    └────┬────┘
                         │
                         ▼
                 ┌───────────────┐
                 │  SELECT_AI    │◄──────────────┐
                 └───────┬───────┘               │
                         │                       │
           ┌─────────────┼─────────────┐         │
           │ [OpenAI]    │ [Claude]    │ [其他]  │
           ▼             ▼             ▼         │
    ┌──────────┐  ┌──────────┐  ┌──────────┐    │
    │ OpenAI   │  │ Claude   │  │ Custom   │    │
    └────┬─────┘  └────┬─────┘  └────┬─────┘    │
         │             │             │          │
         └─────────────┼─────────────┘          │
                       ▼                        │
               ┌───────────────┐                │
               │   LOAD_DOC    │                │
               └───────┬───────┘                │
                       │                        │
         ┌─────────────┼─────────────┐          │
         │ [单文档]    │ [多文档]    │ [无文档] │
         ▼             ▼             ▼          │
    自动选择       用户选择        错误 ────────┘
         │             │
         └──────┬──────┘
                ▼
        ┌───────────────────┐
        │  EXTRACT_OUTLINE  │
        └─────────┬─────────┘
                  │
                  ▼
         ┌─────────────────┐
         │  REVIEW_OUTLINE │◄──────┐
         └────────┬────────┘       │
                  │                │
        ┌─────────┼─────────┐      │
        │ [通过]  │ [修改]  │      │
        ▼         └─────────┼──────┘
        │                   │
        │                   ▼
        │          手动编辑大纲
        │                   │
        └───────────────────┤
                            ▼
                  ┌───────────────────┐
                  │  PLAN_STRUCTURE   │
                  └─────────┬─────────┘
                            │
                            ▼
                  ┌─────────────────┐
                  │  REVIEW_PLAN    │◄──────┐
                  └────────┬────────┘       │
                           │                │
                 ┌─────────┼─────────┐      │
                 │ [通过]  │ [修改]  │      │
                 ▼         └─────────┼──────┘
                 │                   │
                 │                   ▼
                 │          调整幻灯片数量/布局
                 │                   │
                 └───────────────────┤
                                     ▼
                          ┌───────────────────┐
                          │  CHECK_RESOURCES  │
                          └─────────┬─────────┘
                                    │
                    ┌───────────────┼───────────────┐
                    │ [充足]        │ [不足]        │
                    ▼               ▼               │
                    │      ┌───────────────────┐    │
                    │      │ REQUEST_PERMISSION│◄──┐│
                    │      └─────────┬─────────┘   ││
                    │                │             ││
                    │    ┌───────────┼───────────┐ ││
                    │    │ [AI扩写]  │ [跳过]    │ ││
                    │    ▼           ▼           │ ││
                    │    │      ┌───────────┐    │ ││
                    │    │      │ AI_EXPAND │    │ ││
                    │    │      └─────┬─────┘    │ ││
                    │    │            │          │ ││
                    │    └────────────┼──────────┘ ││
                    │                 │            ││
                    └─────────────────┼────────────┘│
                                      ▼             │
                              ┌───────────────┐     │
                              │   BUILD_PPT   │     │
                              └───────┬───────┘     │
                                      │             │
                                      ▼             │
                              ┌───────────────┐     │
                              │   AI_REVIEW   │     │
                              └───────┬───────┘     │
                                      │             │
                                      ▼             │
                             ┌─────────────────┐    │
                             │  USER_CONFIRM   │◄───┘
                             └────────┬────────┘
                                      │
                        ┌─────────────┼─────────────┐
                        │ [通过]      │ [修改]      │
                        ▼             └─────────────┤
                        │                           │
                        │                           ▼
                        │                   返回修改阶段
                        │                           │
                        └───────────────────────────┤
                                                    ▼
                                            ┌───────────────┐
                                            │   COMPLETE    │
                                            └───────────────┘
```

---

## 工作流上下文

`WorkflowContext` 类保存工作流执行过程中的所有状态：

```python
class WorkflowContext:
    def __init__(self, workspace: Workspace, settings: Settings):
        # 基础信息
        self.workspace = workspace          # 工作目录
        self.settings = settings            # 配置设置
        self.state = WorkflowState.INIT     # 当前状态
        
        # 文档相关
        self.selected_provider: str | None = None   # 选中的 AI 提供商
        self.document_path: str | None = None       # 文档路径
        self.parsed_document: ParsedDocument | None = None  # 解析后的文档
        self.outline: Outline | None = None         # 提取的大纲
        
        # 计划相关
        self.plan: PresentationPlan | None = None   # PPT 计划
        self.output_path: str | None = None         # 输出路径
        
        # 审核相关
        self.review_report: ReviewReport | None = None  # 审核报告
        
        # 错误处理
        self.errors: list[str] = []         # 错误列表
        self.warnings: list[str] = []       # 警告列表
        
        # 扩展数据
        self.metadata: dict[str, Any] = {}  # 其他元数据
```

---

## 步骤结果

每个步骤返回 `StepResult` 对象：

```python
class StepResult:
    success: bool              # 是否成功
    next_state: WorkflowState  # 下一个状态
    message: str               # 显示消息
    
    # 用户交互
    requires_input: bool       # 是否需要用户输入
    input_prompt: str          # 输入提示
    input_options: list[str]   # 可选项
```

### 创建步骤结果

```python
# 成功，继续下一步
result = StepResult.ok(
    next_state=WorkflowState.NEXT_STEP,
    message="操作成功"
)

# 需要用户输入
result = StepResult.wait(
    prompt="请选择:",
    options=["选项1", "选项2"],
    message="请确认"
)

# 错误
result = StepResult.error("发生错误")
```

---

## 步骤实现示例

### 选择 AI 提供商

```python
def step_select_ai(ctx: WorkflowContext) -> StepResult:
    """步骤: 选择 AI 提供商"""
    providers = ctx.settings.providers.keys()
    
    if not providers:
        return StepResult.error("未配置 AI 提供商")
    
    options = list(providers)
    if ctx.settings.default_provider in providers:
        options.insert(0, f"{ctx.settings.default_provider} (默认)")
    
    return StepResult.wait(
        prompt="选择 AI 提供商",
        options=options,
        message="请选择要使用的 AI 提供商"
    )
```

### 加载文档

```python
def step_load_doc(ctx: WorkflowContext) -> StepResult:
    """步骤: 加载文档"""
    documents = ctx.workspace.list_documents()
    
    if not documents:
        return StepResult.error("未找到文档")
    
    if len(documents) == 1:
        # 自动选择单个文档
        doc_path = documents[0]
        ctx.document_path = str(doc_path)
        
        # 解析文档
        parser = DocxParser()
        ctx.parsed_document = parser.parse(doc_path)
        
        return StepResult.ok(
            next_state=WorkflowState.EXTRACT_OUTLINE,
            message=f"已加载: {doc_path.name}"
        )
    
    # 多个文档，让用户选择
    return StepResult.wait(
        prompt="选择文档",
        options=[d.name for d in documents]
    )
```

### 提取大纲

```python
def step_extract_outline(ctx: WorkflowContext) -> StepResult:
    """步骤: 提取大纲"""
    if ctx.parsed_document is None:
        return StepResult.error("未加载文档")
    
    extractor = OutlineExtractor()
    ctx.outline = extractor.extract(ctx.parsed_document)
    
    # 显示大纲供审核
    return StepResult.wait(
        prompt="大纲是否正确?",
        options=["Y - 通过", "N - 修改"],
        message=f"提取的大纲:\n{ctx.outline}"
    )
```

---

## 用户交互处理

### 状态转换

```python
def transition(self, action: str) -> WorkflowState:
    """根据用户操作转换状态"""
    state = self.ctx.state
    
    if state == WorkflowState.REVIEW_OUTLINE:
        if action.lower() in ("y", "yes", "通过"):
            self.ctx.state = WorkflowState.PLAN_STRUCTURE
        elif action.lower() in ("n", "no", "修改"):
            self.ctx.state = WorkflowState.EXTRACT_OUTLINE
    
    elif state == WorkflowState.REVIEW_PLAN:
        if action.lower() in ("y", "yes", "通过"):
            self.ctx.state = WorkflowState.CHECK_RESOURCES
        elif action.lower() in ("n", "no", "修改"):
            self.ctx.state = WorkflowState.PLAN_STRUCTURE
    
    # ... 其他状态转换
    
    return self.ctx.state
```

### 主循环

```python
def run_workflow(workspace: Workspace, settings: Settings):
    """运行工作流主循环"""
    workflow = Workflow(workspace, settings)
    workflow.ctx.state = WorkflowState.SELECT_AI
    
    while not workflow.is_complete():
        result = workflow.run_step()
        
        # 显示消息
        if result.message:
            console.print(result.message)
        
        # 处理用户输入
        if result.requires_input:
            action = Prompt.ask(
                result.input_prompt,
                choices=result.input_options
            )
            workflow.transition(action)
    
    # 完成
    if workflow.ctx.state == WorkflowState.COMPLETE:
        console.print("构建完成!")
    else:
        console.print("构建失败")
```

---

## 错误处理

### 错误状态

当步骤返回错误时，工作流进入 `ERROR` 状态：

```python
# 在步骤中
if some_error:
    return StepResult.error("错误描述")

# 工作流自动进入 ERROR 状态
```

### 错误恢复

```python
# 用户可以选择重试或取消
if workflow.ctx.state == WorkflowState.ERROR:
    action = Prompt.ask("如何处理?", choices=["重试", "取消"])
    if action == "重试":
        workflow.ctx.state = previous_state
        workflow.ctx.errors.clear()
```

---

## 会话持久化

### 保存会话

```python
session = Session(
    id="unique-id",
    workspace_path=workspace.root,
    state=workflow.ctx.state.name,
    metadata={
        "document": ctx.document_path,
        "provider": ctx.selected_provider,
    }
)
session.save()
```

### 恢复会话

```python
session = Session.load(workspace.root / ".pptxflow" / "session.json")
if session:
    workflow.ctx.state = WorkflowState[session.state]
    # 恢复其他状态...
```

---

## 扩展工作流

### 添加新状态

1. 在 `WorkflowState` 枚举中添加：

```python
class WorkflowState(Enum):
    # ... 现有状态
    NEW_STEP = auto()
```

2. 实现步骤函数：

```python
def step_new_step(ctx: WorkflowContext) -> StepResult:
    # 实现逻辑
    pass
```

3. 注册步骤：

```python
workflow.register_step(WorkflowState.NEW_STEP, step_new_step)
```

4. 添加状态转换：

```python
def transition(self, action: str) -> WorkflowState:
    # ... 现有转换
    elif self.ctx.state == WorkflowState.NEW_STEP:
        if action == "continue":
            self.ctx.state = WorkflowState.NEXT_STATE
```

---

## 最佳实践

### 步骤设计原则

1. **单一职责**: 每个步骤只做一件事
2. **幂等性**: 重复执行不会产生副作用
3. **可回滚**: 记录足够信息以便恢复
4. **清晰输出**: 用户能理解当前状态

### 错误处理原则

1. **明确错误**: 使用具体的错误消息
2. **记录上下文**: 保存错误发生时的状态
3. **提供选项**: 让用户选择重试或取消

### 性能考虑

1. **懒加载**: 按需加载大型资源
2. **缓存**: 缓存重复使用的数据
3. **异步**: 耗时操作使用异步执行
