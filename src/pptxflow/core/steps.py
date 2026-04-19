"""Workflow steps implementation for PPTXFlow."""


from pptxflow.core.workflow import StepResult, WorkflowContext, WorkflowState
from pptxflow.parser.docx_parser import DocxParser
from pptxflow.parser.outline_extractor import OutlineExtractor


def step_select_ai(ctx: WorkflowContext) -> StepResult:
    """Step: Select AI provider."""
    providers = ctx.settings.providers.keys()

    if not providers:
        return StepResult.wait(
            prompt="请配置 AI 提供商",
            options=["配置 OpenAI", "配置 Claude", "配置本地模型"],
            message="未找到已配置的 AI 提供商",
        )

    options = list(providers)
    if ctx.settings.default_provider in providers:
        options.insert(0, f"{ctx.settings.default_provider} (默认)")

    ctx.state = WorkflowState.SELECT_AI
    return StepResult.wait(
        prompt="选择 AI 提供商",
        options=options,
        message="🤖 请选择要使用的 AI 提供商",
    )


def step_load_doc(ctx: WorkflowContext) -> StepResult:
    """Step: Load document from workspace."""
    workspace = ctx.workspace

    # List available documents
    documents = workspace.list_documents()

    if not documents:
        return StepResult.error(
            "未找到文档。请将 Word 文档 (.docx) 放入 docx/ 文件夹。"
        )

    if len(documents) == 1:
        # Auto-select single document
        doc_path = documents[0]
        ctx.document_path = str(doc_path)

        # Parse document
        parser = DocxParser()
        ctx.parsed_document = parser.parse(doc_path)

        return StepResult.ok(
            next_state=WorkflowState.EXTRACT_OUTLINE,
            message=f"📄 已加载文档: {doc_path.name}",
        )

    # Multiple documents - let user choose
    return StepResult.wait(
        prompt="选择要处理的文档",
        options=[d.name for d in documents],
        message=f"📁 发现 {len(documents)} 个文档",
    )


def step_extract_outline(ctx: WorkflowContext) -> StepResult:
    """Step: Extract outline from document."""
    if ctx.parsed_document is None:
        return StepResult.error("未加载文档")

    extractor = OutlineExtractor()
    ctx.outline = extractor.extract(ctx.parsed_document)

    # Show outline for review
    outline_str = str(ctx.outline)

    ctx.state = WorkflowState.REVIEW_OUTLINE
    return StepResult.wait(
        prompt="大纲是否正确?",
        options=["Y - 通过", "N - 修改"],
        message=f"📝 提取的大纲:\n\n{outline_str}\n",
    )


def step_plan_structure(ctx: WorkflowContext) -> StepResult:
    """Step: Plan presentation structure."""
    if ctx.outline is None:
        return StepResult.error("未提取大纲")

    extractor = OutlineExtractor()

    # Get available images
    images = ctx.workspace.list_images()
    image_names = [img.filename for img in images]

    # Generate plan
    ctx.plan = extractor.generate_plan(ctx.outline, image_names)

    # Match images
    if image_names:
        ctx.plan = extractor.match_images(ctx.plan, image_names)

    # Show plan for review
    plan_str = str(ctx.plan)

    ctx.state = WorkflowState.REVIEW_PLAN
    return StepResult.wait(
        prompt="结构规划是否满意?",
        options=["Y - 通过", "N - 修改"],
        message=f"📊 PPT 结构规划:\n\n{plan_str}\n",
    )


def step_check_resources(ctx: WorkflowContext) -> StepResult:
    """Step: Check if all resources are available."""
    if ctx.plan is None:
        return StepResult.error("未生成计划")

    missing = ctx.plan.images_missing

    if not missing:
        return StepResult.ok(
            next_state=WorkflowState.BUILD_PPT,
            message="✅ 所有资源已就绪",
        )

    # Resources missing - ask for permission
    missing_str = "\n".join(f"  - {img}" for img in missing)

    ctx.state = WorkflowState.REQUEST_PERMISSION
    return StepResult.wait(
        prompt="缺少部分图片资源，如何处理?",
        options=["AI 帮助补充", "跳过继续", "取消"],
        message=f"❓ 缺少以下图片:\n{missing_str}\n",
    )


def step_build_ppt(ctx: WorkflowContext) -> StepResult:
    """Step: Build the PPT."""
    from pptxflow.generator.pptx_builder import PPTXBuilder

    if ctx.plan is None or ctx.parsed_document is None:
        return StepResult.error("缺少必要数据")

    builder = PPTXBuilder(ctx.workspace, ctx.settings)
    output_path = builder.build(ctx.plan, ctx.parsed_document)

    ctx.output_path = str(output_path)

    return StepResult.ok(
        next_state=WorkflowState.AI_REVIEW,
        message=f"📁 已生成: {output_path}",
    )


def step_ai_review(ctx: WorkflowContext) -> StepResult:
    """Step: AI review of the generated PPT."""
    from pptxflow.ai.reviewer import ReviewerService

    if not ctx.settings.review.enabled:
        return StepResult.ok(
            next_state=WorkflowState.USER_CONFIRM,
            message="⏭️ AI 审核已禁用",
        )

    reviewer = ReviewerService(ctx.settings)

    # Get PPT content for review
    # For now, use the plan as the content to review
    content = str(ctx.plan) if ctx.plan else ""

    ctx.review_report = reviewer.review_sync(content)

    # Show review results
    report_str = str(ctx.review_report)

    ctx.state = WorkflowState.USER_CONFIRM
    return StepResult.wait(
        prompt="是否需要修改?",
        options=["N - 通过", "Y - 修改"],
        message=f"🔍 审核报告:\n\n{report_str}\n",
    )


def step_complete(ctx: WorkflowContext) -> StepResult:
    """Step: Complete the workflow."""
    ctx.state = WorkflowState.COMPLETE

    summary = []
    summary.append("✅ PPT 构建完成!")
    summary.append(f"📁 输出: {ctx.output_path}")
    if ctx.plan:
        summary.append(f"📊 幻灯片数: {len(ctx.plan.slides)}")

    return StepResult.ok(
        next_state=WorkflowState.COMPLETE,
        message="\n".join(summary),
    )
