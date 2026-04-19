"""Outline extractor for PPTXFlow."""


from pptxflow.models.document import ParsedDocument, Section
from pptxflow.models.outline import Outline, OutlineItem, PresentationPlan, SlidePlan


class OutlineExtractor:
    """Extract and refine outline from parsed documents."""

    def extract(self, document: ParsedDocument) -> Outline:
        """
        Extract outline from a parsed document.

        Args:
            document: Parsed document

        Returns:
            Outline structure
        """
        items = [self._section_to_item(s, i) for i, s in enumerate(document.sections)]
        return Outline(title=document.title, items=items)

    def _section_to_item(self, section: Section, order: int) -> OutlineItem:
        """Convert a section to an outline item."""
        return OutlineItem(
            level=section.level,
            title=section.title,
            order=order,
            content_summary=section.content[:200] if section.content else None,
            children=[self._section_to_item(s, i) for i, s in enumerate(section.subsections)],
        )

    def generate_plan(
        self,
        outline: Outline,
        available_images: list[str] | None = None,
    ) -> PresentationPlan:
        """
        Generate a presentation plan from an outline.

        Args:
            outline: Document outline
            available_images: List of available image filenames

        Returns:
            PresentationPlan with slide details
        """
        slides: list[SlidePlan] = []
        images_needed: list[str] = []
        images_available = available_images or []

        # Title slide
        slides.append(
            SlidePlan(
                order=1,
                title=outline.title,
                layout="title",
                needs_image=True,
                image_suggestion="封面图片或 Logo",
            )
        )
        images_needed.append("封面图片或 Logo")

        # Content slides
        slide_order = 2
        for item in outline.items:
            slide, needed = self._item_to_slide(item, slide_order, images_available)
            slides.append(slide)
            images_needed.extend(needed)
            slide_order += 1

            # Handle nested items
            for child in item.children:
                slide, needed = self._item_to_slide(child, slide_order, images_available)
                slides.append(slide)
                images_needed.extend(needed)
                slide_order += 1

        # Determine missing images
        images_missing = [img for img in images_needed if not self._find_image(img, images_available)]

        return PresentationPlan(
            title=outline.title,
            slides=slides,
            total_images_needed=len(images_needed),
            images_available=images_available,
            images_missing=images_missing,
        )

    def _item_to_slide(
        self,
        item: OutlineItem,
        order: int,
        available_images: list[str],
    ) -> tuple[SlidePlan, list[str]]:
        """Convert an outline item to a slide plan."""
        # Determine if image is needed based on content
        needs_image = self._should_have_image(item)
        image_suggestion = None
        images_needed: list[str] = []

        if needs_image:
            image_suggestion = self._suggest_image(item)
            images_needed.append(image_suggestion)

        return SlidePlan(
            order=order,
            title=item.title,
            content=item.content_summary,
            layout="section_header" if item.level == 1 else "title_and_content",
            needs_image=needs_image,
            image_suggestion=image_suggestion,
        ), images_needed

    def _should_have_image(self, item: OutlineItem) -> bool:
        """Determine if a slide should have an image."""
        # Heuristics for image need
        keywords = [
            "架构", "流程", "图", "图表", "界面", "截图",
            "示例", "案例", "产品", "logo", "界面",
        ]
        text = f"{item.title} {item.content_summary or ''}".lower()
        return any(kw in text for kw in keywords)

    def _suggest_image(self, item: OutlineItem) -> str:
        """Suggest what image might be needed for a slide."""
        title = item.title.lower()

        if "架构" in title:
            return "架构图"
        if "流程" in title:
            return "流程图"
        if "界面" in title or "截图" in title:
            return "界面截图"
        if "产品" in title:
            return "产品图片"
        if "案例" in title or "示例" in title:
            return "案例图片"
        if "logo" in title:
            return "Logo"

        return f"{item.title}相关配图"

    def _find_image(self, suggestion: str, available: list[str]) -> str | None:
        """Find a matching image from available images."""
        suggestion_lower = suggestion.lower()
        for img in available:
            img_lower = img.lower()
            # Simple matching - check if suggestion keywords are in filename
            if any(kw in img_lower for kw in suggestion_lower.split()):
                return img
        return None

    def match_images(
        self,
        plan: PresentationPlan,
        available_images: list[str],
    ) -> PresentationPlan:
        """
        Match available images to slides in the plan.

        Args:
            plan: Presentation plan
            available_images: List of available image filenames

        Returns:
            Updated PresentationPlan with image paths filled in
        """
        for slide in plan.slides:
            if slide.needs_image and slide.image_suggestion:
                matched = self._find_image(slide.image_suggestion, available_images)
                if matched:
                    slide.image_path = matched
                    plan.images_missing = [
                        img for img in plan.images_missing
                        if img != slide.image_suggestion
                    ]

        return plan
