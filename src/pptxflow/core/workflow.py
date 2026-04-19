"""Workflow engine for PPTXFlow."""

from collections.abc import Callable
from enum import Enum, auto
from typing import Any

from pptxflow.models.config import Settings
from pptxflow.models.document import Workspace
from pptxflow.models.outline import Outline, PresentationPlan
from pptxflow.models.review import ReviewReport


class WorkflowState(Enum):
    """States in the PPTXFlow workflow."""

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


class WorkflowContext:
    """Context object passed through workflow steps."""

    def __init__(self, workspace: Workspace, settings: Settings):
        self.workspace = workspace
        self.settings = settings
        self.state = WorkflowState.INIT
        self.selected_provider: str | None = None
        self.document_path: str | None = None
        self.parsed_document: Any = None
        self.outline: Outline | None = None
        self.plan: PresentationPlan | None = None
        self.output_path: str | None = None
        self.review_report: ReviewReport | None = None
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.metadata: dict[str, Any] = {}

    def to_dict(self) -> dict[str, Any]:
        """Convert context to dictionary for serialization."""
        return {
            "workspace": str(self.workspace.root),
            "state": self.state.name,
            "selected_provider": self.selected_provider,
            "document_path": self.document_path,
            "outline": str(self.outline) if self.outline else None,
            "plan": str(self.plan) if self.plan else None,
            "output_path": self.output_path,
            "errors": self.errors,
            "warnings": self.warnings,
        }


class StepResult:
    """Result of a workflow step execution."""

    def __init__(
        self,
        success: bool,
        next_state: WorkflowState | None = None,
        message: str = "",
        data: dict[str, Any] | None = None,
        requires_input: bool = False,
        input_prompt: str = "",
        input_options: list[str] | None = None,
    ):
        self.success = success
        self.next_state = next_state
        self.message = message
        self.data = data or {}
        self.requires_input = requires_input
        self.input_prompt = input_prompt
        self.input_options = input_options or []

    @classmethod
    def ok(cls, next_state: WorkflowState, message: str = "") -> "StepResult":
        """Create a successful result."""
        return cls(success=True, next_state=next_state, message=message)

    @classmethod
    def wait(
        cls,
        prompt: str,
        options: list[str] | None = None,
        message: str = "",
    ) -> "StepResult":
        """Create a result that requires user input."""
        return cls(
            success=True,
            requires_input=True,
            input_prompt=prompt,
            input_options=options,
            message=message,
        )

    @classmethod
    def error(cls, message: str) -> "StepResult":
        """Create an error result."""
        return cls(success=False, next_state=WorkflowState.ERROR, message=message)


StepCallable = Callable[[WorkflowContext], StepResult]


class Workflow:
    """Main workflow orchestrator for PPTXFlow."""

    def __init__(self, workspace: Workspace, settings: Settings):
        self.ctx = WorkflowContext(workspace, settings)
        self.steps: dict[WorkflowState, StepCallable] = {}
        self._register_default_steps()

    def _register_default_steps(self) -> None:
        """Register default workflow steps."""
        from pptxflow.core.steps import (
            step_check_resources,
            step_extract_outline,
            step_load_doc,
            step_plan_structure,
            step_select_ai,
        )

        self.register_step(WorkflowState.SELECT_AI, step_select_ai)
        self.register_step(WorkflowState.LOAD_DOC, step_load_doc)
        self.register_step(WorkflowState.EXTRACT_OUTLINE, step_extract_outline)
        self.register_step(WorkflowState.PLAN_STRUCTURE, step_plan_structure)
        self.register_step(WorkflowState.CHECK_RESOURCES, step_check_resources)

    def register_step(self, state: WorkflowState, step: StepCallable) -> None:
        """Register a step for a specific state."""
        self.steps[state] = step

    def run_step(self) -> StepResult:
        """Execute the current step."""
        current_state = self.ctx.state
        step_fn = self.steps.get(current_state)

        if step_fn is None:
            return StepResult.error(f"No step registered for state: {current_state.name}")

        try:
            result = step_fn(self.ctx)
            if result.success and result.next_state:
                self.ctx.state = result.next_state
            return result
        except Exception as e:
            self.ctx.errors.append(str(e))
            return StepResult.error(str(e))

    def transition(self, action: str) -> WorkflowState:
        """Transition to a new state based on user action."""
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

        elif state == WorkflowState.REQUEST_PERMISSION:
            if action.lower() in ("y", "yes", "扩写"):
                self.ctx.state = WorkflowState.AI_EXPAND
            elif action.lower() in ("n", "no", "跳过"):
                self.ctx.state = WorkflowState.BUILD_PPT
            elif action.lower() in ("c", "cancel", "取消"):
                self.ctx.state = WorkflowState.ERROR

        elif state == WorkflowState.USER_CONFIRM:
            if action.lower() in ("y", "yes", "通过"):
                self.ctx.state = WorkflowState.COMPLETE
            elif action.lower() in ("n", "no", "修改"):
                self.ctx.state = WorkflowState.BUILD_PPT

        return self.ctx.state

    def is_complete(self) -> bool:
        """Check if workflow is complete."""
        return self.ctx.state in (WorkflowState.COMPLETE, WorkflowState.ERROR)

    def is_waiting_for_input(self) -> bool:
        """Check if workflow is waiting for user input."""
        return self.ctx.state in (
            WorkflowState.REVIEW_OUTLINE,
            WorkflowState.REVIEW_PLAN,
            WorkflowState.REQUEST_PERMISSION,
            WorkflowState.USER_CONFIRM,
        )
