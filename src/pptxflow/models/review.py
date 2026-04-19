"""Review models for PPTXFlow."""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ReviewResult:
    """Result from a single AI reviewer."""

    reviewer_id: str
    reviewer_name: str
    model: str
    score: float = 0.0
    strengths: list[str] = field(default_factory=list)
    suggestions: list[str] = field(default_factory=list)
    raw_response: str = ""

    @property
    def is_positive(self) -> bool:
        """Check if review is positive (score >= 7)."""
        return self.score >= 7.0

    def __str__(self) -> str:
        """String representation for display."""
        lines = [f"审核官: {self.reviewer_name} ({self.model})"]
        lines.append(f"评分: {self.score:.1f}/10")
        lines.append("")

        if self.strengths:
            lines.append("✅ 优点:")
            for s in self.strengths:
                lines.append(f"   • {s}")

        if self.suggestions:
            lines.append("⚠️ 建议:")
            for s in self.suggestions:
                lines.append(f"   • {s}")

        return "\n".join(lines)


@dataclass
class ReviewReport:
    """Aggregated review report from all reviewers."""

    results: list[ReviewResult] = field(default_factory=list)

    @property
    def average_score(self) -> float:
        """Calculate average score across all reviewers."""
        if not self.results:
            return 0.0
        return sum(r.score for r in self.results) / len(self.results)

    @property
    def all_strengths(self) -> list[str]:
        """Collect all strengths from all reviewers."""
        strengths: list[str] = []
        for r in self.results:
            strengths.extend(r.strengths)
        return strengths

    @property
    def all_suggestions(self) -> list[str]:
        """Collect all suggestions from all reviewers."""
        suggestions: list[str] = []
        for r in self.results:
            suggestions.extend(r.suggestions)
        return suggestions

    @property
    def is_approved(self) -> bool:
        """Check if overall review is approved."""
        return self.average_score >= 7.0

    def __str__(self) -> str:
        """String representation for display."""
        lines = ["=" * 50, "AI 审核报告", "=" * 50, ""]

        for r in self.results:
            lines.append(str(r))
            lines.append("-" * 50)

        lines.append(f"\n综合评分: {self.average_score:.1f}/10")
        lines.append(f"审核结果: {'✅ 通过' if self.is_approved else '❌ 需要修改'}")

        return "\n".join(lines)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "average_score": self.average_score,
            "is_approved": self.is_approved,
            "results": [
                {
                    "reviewer_name": r.reviewer_name,
                    "model": r.model,
                    "score": r.score,
                    "strengths": r.strengths,
                    "suggestions": r.suggestions,
                }
                for r in self.results
            ],
        }
