"""AI reviewer service for PPTXFlow."""

import asyncio
from typing import Any

import httpx

from pptxflow.models.config import Settings
from pptxflow.models.review import ReviewReport, ReviewResult


class ReviewerService:
    """Multi-AI reviewer service using ChatGPTBox API."""

    def __init__(self, settings: Settings) -> None:
        """Initialize reviewer service."""
        self.settings = settings
        self.base_url = settings.review.chatgptbox_url
        self.timeout = settings.review.timeout

    async def review(
        self,
        content: str,
        reviewers: list[dict[str, Any]] | None = None,
        criteria: list[str] | None = None,
    ) -> ReviewReport:
        """
        Run parallel reviews from multiple AI reviewers.

        Args:
            content: PPT content to review
            reviewers: List of reviewer configs (uses settings if None)
            criteria: Review criteria (uses settings if None)

        Returns:
            Aggregated review report
        """
        if reviewers is None:
            reviewers = [r.model_dump() for r in self.settings.review.reviewers]

        if criteria is None:
            criteria = ["结构", "内容", "表达", "逻辑", "创意"]

        # Run reviews in parallel
        tasks = [
            self._review_single(content, reviewer, criteria)
            for reviewer in reviewers
        ]

        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Collect successful results
        review_results: list[ReviewResult] = []
        for i, result in enumerate(results):
            if isinstance(result, ReviewResult):
                review_results.append(result)
            elif isinstance(result, Exception):
                review_results.append(
                    ReviewResult(
                        reviewer_id=str(i),
                        reviewer_name=f"Reviewer {i + 1}",
                        model="unknown",
                        score=0.0,
                        suggestions=[f"审核失败: {result}"],
                    )
                )

        return ReviewReport(results=review_results)

    def review_sync(
        self,
        content: str,
        reviewers: list[dict[str, Any]] | None = None,
        criteria: list[str] | None = None,
    ) -> ReviewReport:
        """Synchronous wrapper for review."""
        return asyncio.run(self.review(content, reviewers, criteria))

    async def _review_single(
        self,
        content: str,
        reviewer: dict[str, Any],
        criteria: list[str],
    ) -> ReviewResult:
        """Call a single reviewer via ChatGPTBox API."""
        model = reviewer.get("model", "gpt-4o")
        name = reviewer.get("name", f"Reviewer ({model})")
        focus = reviewer.get("focus", criteria)

        # Build review prompt
        system_prompt = self._build_review_prompt(focus)
        user_prompt = f"""请审核以下 PPT 内容:

{content}

请从以下维度进行评审: {', '.join(focus)}

请提供:
1. 总体评分 (1-10)
2. 优点列表
3. 改进建议列表

格式要求:
评分: X/10
优点:
- ...
建议:
- ...
"""

        try:
            response = await self._call_chatgptbox(model, user_prompt, system_prompt)
            return self._parse_review_response(reviewer, response)

        except Exception as e:
            return ReviewResult(
                reviewer_id=str(hash(reviewer)),
                reviewer_name=name,
                model=model,
                score=0.0,
                suggestions=[f"API 调用失败: {e}"],
            )

    async def _call_chatgptbox(
        self,
        model: str,
        prompt: str,
        system_prompt: str | None = None,
    ) -> str:
        """Call ChatGPTBox API server."""
        messages = []

        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 2000,
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/v1/chat/completions",
                json=payload,
            )
            response.raise_for_status()
            data = response.json()

        return str(data["choices"][0]["message"]["content"])

    def _build_review_prompt(self, focus_areas: list[str]) -> str:
        """Build system prompt for reviewer."""
        return f"""你是一位专业的 PPT 审核专家。

你的职责是从以下维度评审 PPT 内容:
{chr(10).join(f'- {area}' for area in focus_areas)}

评审要求:
1. 客观公正，基于专业标准
2. 提供具体、可操作的建议
3. 评分范围 1-10，7分及以上为通过
4. 指出优点和改进空间

请用中文回复。"""

    def _parse_review_response(
        self,
        reviewer: dict[str, Any],
        response: str,
    ) -> ReviewResult:
        """Parse AI response into ReviewResult."""
        import re

        model = reviewer.get("model", "unknown")
        name = reviewer.get("name", f"Reviewer ({model})")

        # Parse score
        score_match = re.search(r"评分[:：]\s*(\d+(?:\.\d+)?)\s*/\s*10", response)
        score = float(score_match.group(1)) if score_match else 7.0

        # Parse strengths
        strengths: list[str] = []
        strengths_section = re.search(
            r"优点[:：]\s*(.*?)(?=建议|改进|$)", response, re.DOTALL
        )
        if strengths_section:
            strengths = re.findall(r"[-•]\s*(.+)", strengths_section.group(1))

        # Parse suggestions
        suggestions: list[str] = []
        suggestions_section = re.search(
            r"(?:建议|改进)[:：]\s*(.*?)$", response, re.DOTALL
        )
        if suggestions_section:
            suggestions = re.findall(r"[-•]\s*(.+)", suggestions_section.group(1))

        return ReviewResult(
            reviewer_id=str(hash(reviewer)),
            reviewer_name=name,
            model=model,
            score=score,
            strengths=strengths,
            suggestions=suggestions,
            raw_response=response,
        )


class DirectReviewerService(ReviewerService):
    """Reviewer service that calls AI APIs directly (without ChatGPTBox)."""

    async def _call_chatgptbox(
        self,
        model: str,
        prompt: str,
        system_prompt: str | None = None,
    ) -> str:
        """Call AI provider directly."""
        from pptxflow.ai.providers import ProviderRegistry

        # Determine provider from model name
        if model.startswith("gpt") or model.startswith("o1"):
            provider_name = "openai"
        elif model.startswith("claude"):
            provider_name = "claude"
        else:
            provider_name = "openai"

        config = self.settings.get_provider_config(provider_name)
        if config is None:
            raise ValueError(f"No configuration for provider: {provider_name}")

        provider = ProviderRegistry.create(
            provider_name,
            api_key=config.api_key,
            api_base_url=config.api_base_url,
            model=model,
        )

        return await provider.generate(prompt, system_prompt=system_prompt)
