"""AI content processing services."""

from dataclasses import dataclass

from pptplux.ai.base import AIServiceBase
from pptplux.core.models import (
    AIContentFeatures,
    BulletItem,
    ContentType,
    DocumentSection,
    DocumentStructure,
    SlideContent,
    SlideLayoutType,
)


@dataclass
class ProcessingContext:
    """Context for content processing."""

    document: DocumentStructure
    features: AIContentFeatures
    ai_service: AIServiceBase | None = None


class ContentProcessor:
    """Process document content using AI features."""

    def __init__(self, ai_service: AIServiceBase | None = None) -> None:
        """Initialize the content processor."""
        self.ai_service = ai_service

    async def process(
        self,
        document: DocumentStructure,
        features: AIContentFeatures,
    ) -> DocumentStructure:
        """
        Process a document structure with AI features.

        Args:
            document: The parsed document structure
            features: Feature toggles for processing

        Returns:
            Processed document structure with enhanced content
        """
        if not self.ai_service:
            # Return unchanged if no AI service configured
            return document

        context = ProcessingContext(
            document=document,
            features=features,
            ai_service=self.ai_service,
        )

        # Apply features in order
        if features.structure_transform:
            await self._transform_structure(context)

        if features.title_optimization:
            await self._optimize_titles(context)

        if features.summary_generation:
            await self._generate_summaries(context)

        if features.text_simplification:
            await self._simplify_text(context)

        if features.speaker_notes:
            await self._generate_speaker_notes(context)

        return context.document

    async def _transform_structure(self, context: ProcessingContext) -> None:
        """Transform document structure into optimized slides."""
        # Regenerate slides from sections with AI assistance
        new_slides: list[SlideContent] = []

        for order, section in enumerate(context.document.sections):
            slide = await self._section_to_slide(section, order, context)
            new_slides.append(slide)

        context.document.all_slides = new_slides

    async def _optimize_titles(self, context: ProcessingContext) -> None:
        """Optimize slide titles using AI."""
        if not context.ai_service:
            return

        for slide in context.document.all_slides:
            optimized = await self._get_optimized_title(slide.title, slide, context)
            if optimized:
                slide.title = optimized

    async def _generate_summaries(self, context: ProcessingContext) -> None:
        """Generate summaries for long content."""
        if not context.ai_service:
            return

        for slide in context.document.all_slides:
            if slide.text and len(slide.text) > 200:
                summary = await self._get_summary(slide.text, context)
                if summary:
                    slide.text = summary

    async def _simplify_text(self, context: ProcessingContext) -> None:
        """Convert long text to bullet points."""
        if not context.ai_service:
            return

        for slide in context.document.all_slides:
            if slide.text and len(slide.text) > 150:
                bullets = await self._text_to_bullets(slide.text, context)
                if bullets:
                    slide.text = None
                    slide.bullets = bullets
                    slide.content_type = ContentType.BULLET_LIST

    async def _generate_speaker_notes(self, context: ProcessingContext) -> None:
        """Generate speaker notes for slides."""
        if not context.ai_service:
            return

        for slide in context.document.all_slides:
            notes = await self._get_speaker_notes(slide, context)
            if notes:
                slide.speaker_notes = notes

    async def _section_to_slide(
        self,
        section: DocumentSection,
        order: int,
        context: ProcessingContext,
    ) -> SlideContent:
        """Convert a section to a slide with AI enhancement."""
        # Determine layout based on section level
        if section.level == 1:
            layout = SlideLayoutType.SECTION_HEADER
        else:
            layout = SlideLayoutType.TITLE_AND_CONTENT

        # Convert content to bullets if multi-line
        bullets = []
        content_lines = [
            line.strip() for line in section.content.split("\n") if line.strip()
        ]

        if len(content_lines) > 1:
            bullets = [BulletItem(text=line) for line in content_lines]
            content_type = ContentType.BULLET_LIST
            text = None
        elif content_lines:
            text = content_lines[0]
            content_type = ContentType.TEXT
        else:
            text = None
            content_type = ContentType.TEXT

        return SlideContent(
            title=section.title,
            layout=layout,
            content_type=content_type,
            text=text,
            bullets=bullets,
            section=section.title if section.level == 1 else None,
            order=order,
        )

    async def _get_optimized_title(
        self,
        current_title: str,
        slide: SlideContent,
        context: ProcessingContext,
    ) -> str | None:
        """Get an optimized title for a slide."""
        if not context.ai_service:
            return None

        prompt = f"""Improve this slide title to be more impactful and concise.
Current title: {current_title}
Slide content: {slide.text or ', '.join(b.text for b in slide.bullets) or 'No content'}

Return only the improved title, nothing else."""

        try:
            result = await context.ai_service.generate_text(prompt, max_tokens=50)
            return result.strip()
        except Exception:
            return None

    async def _get_summary(self, text: str, context: ProcessingContext) -> str | None:
        """Generate a summary of the text."""
        if not context.ai_service:
            return None

        prompt = f"""Summarize this content in 2-3 sentences, keeping key information:
{text}

Return only the summary, nothing else."""

        try:
            result = await context.ai_service.generate_text(prompt, max_tokens=150)
            return result.strip()
        except Exception:
            return None

    async def _text_to_bullets(
        self, text: str, context: ProcessingContext
    ) -> list[BulletItem]:
        """Convert text to bullet points."""
        if not context.ai_service:
            return []

        prompt = f"""Convert this text into 3-5 concise bullet points.
Each bullet should be on a new line starting with "- ".

Text: {text}

Return only the bullet points, one per line."""

        try:
            result = await context.ai_service.generate_text(prompt, max_tokens=200)
            lines = [line.strip() for line in result.strip().split("\n") if line.strip()]
            bullets = []

            for line in lines:
                # Remove leading dash if present
                if line.startswith("- "):
                    line = line[2:]
                elif line.startswith("-"):
                    line = line[1:]

                if line:
                    bullets.append(BulletItem(text=line.strip()))

            return bullets
        except Exception:
            return []

    async def _get_speaker_notes(
        self, slide: SlideContent, context: ProcessingContext
    ) -> str | None:
        """Generate speaker notes for a slide."""
        if not context.ai_service:
            return None

        content = slide.text or ", ".join(b.text for b in slide.bullets) or "No content"

        prompt = f"""Generate brief speaker notes for this slide.
Title: {slide.title}
Content: {content}

The notes should help the presenter deliver the slide effectively.
Return only the notes, nothing else."""

        try:
            result = await context.ai_service.generate_text(prompt, max_tokens=150)
            return result.strip()
        except Exception:
            return None


class ImageSuggester:
    """Suggest images for slides based on content."""

    def __init__(self, ai_service: AIServiceBase | None = None) -> None:
        """Initialize the image suggester."""
        self.ai_service = ai_service

    async def suggest_images(
        self,
        document: DocumentStructure,
    ) -> dict[int, str]:
        """
        Suggest image prompts for slides.

        Returns:
            Dict mapping slide order to image prompt
        """
        if not self.ai_service:
            return {}

        suggestions: dict[int, str] = {}

        for slide in document.all_slides:
            prompt = await self._generate_image_prompt(slide)
            if prompt:
                suggestions[slide.order] = prompt

        return suggestions

    async def _generate_image_prompt(self, slide: SlideContent) -> str | None:
        """Generate an image prompt for a slide."""
        if not self.ai_service:
            return None

        content = slide.text or ", ".join(b.text for b in slide.bullets) or ""

        if not content:
            return None

        prompt = f"""Generate an image prompt for a presentation slide.

Slide title: {slide.title}
Slide content: {content[:200]}

Create a visual image description that would complement this slide.
The image should be professional and suitable for a business presentation.
Return only the image prompt, nothing else."""

        try:
            result = await self.ai_service.generate_text(prompt, max_tokens=100)
            return result.strip()
        except Exception:
            return None
