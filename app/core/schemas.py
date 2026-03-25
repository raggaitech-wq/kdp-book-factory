from __future__ import annotations

from typing import Any, List, Literal, Optional

from pydantic import BaseModel, Field, field_validator


class BookBrief(BaseModel):
    project_name: str = Field(..., min_length=1)
    niche: str = Field(..., min_length=1)
    book_type: str = Field(..., min_length=1)
    audience: str = Field(..., min_length=1)
    core_outcome: str = Field(..., min_length=1)
    content_level: str = Field(..., min_length=1)
    trim_size: str = Field(..., min_length=1)
    page_target: int = Field(..., ge=1)
    interior_style: str = Field(..., min_length=1)
    tone: str = Field(..., min_length=1)
    section_ideas: List[str] = Field(default_factory=list)
    ai_generated_text: bool = True
    ai_generated_images: bool = False
    human_review_required: bool = True

    @field_validator("section_ideas")
    @classmethod
    def validate_section_ideas(cls, value: List[str]) -> List[str]:
        cleaned = [item.strip() for item in value if item.strip()]
        if not cleaned:
            raise ValueError("section_ideas must contain at least one non-empty item")
        return cleaned


class BlueprintSection(BaseModel):
    title: str = Field(..., min_length=1)
    purpose: str = Field(..., min_length=1)
    page_count: int = Field(..., ge=1)
    page_template_ids: List[str] = Field(default_factory=list)
    notes: Optional[str] = None

    @field_validator("page_template_ids")
    @classmethod
    def validate_template_ids(cls, value: List[str]) -> List[str]:
        cleaned = [item.strip() for item in value if item.strip()]
        if not cleaned:
            raise ValueError("page_template_ids must contain at least one template id")
        return cleaned


class PageTemplateSpec(BaseModel):
    template_id: str = Field(..., min_length=1)
    template_name: str = Field(..., min_length=1)
    layout_type: str = Field(..., min_length=1)
    prompt_slots: List[str] = Field(default_factory=list)
    instructions: Optional[str] = None

    @field_validator("prompt_slots")
    @classmethod
    def validate_prompt_slots(cls, value: List[str]) -> List[str]:
        return [item.strip() for item in value if item.strip()]


class Blueprint(BaseModel):
    project_name: str = Field(..., min_length=1)
    sections: List[BlueprintSection] = Field(default_factory=list)
    page_templates: List[PageTemplateSpec] = Field(default_factory=list)
    generation_rules: dict[str, Any] = Field(default_factory=dict)
    total_pages: int = Field(..., ge=1)

    @field_validator("sections")
    @classmethod
    def validate_sections(cls, value: List[BlueprintSection]) -> List[BlueprintSection]:
        if not value:
            raise ValueError("sections must contain at least one section")
        return value

    @field_validator("page_templates")
    @classmethod
    def validate_page_templates(cls, value: List[PageTemplateSpec]) -> List[PageTemplateSpec]:
        if not value:
            raise ValueError("page_templates must contain at least one template")
        return value

    @field_validator("generation_rules")
    @classmethod
    def validate_generation_rules(cls, value: dict[str, Any]) -> dict[str, Any]:
        if not value:
            raise ValueError("generation_rules must not be empty")
        return value


class ContentBlock(BaseModel):
    block_id: str = Field(..., min_length=1)
    block_type: str = Field(..., min_length=1)
    text: str = Field(..., min_length=1)
    prompt_label: Optional[str] = None


class PageSpec(BaseModel):
    page_number: int = Field(..., ge=1)
    section_title: str = Field(..., min_length=1)
    template_id: str = Field(..., min_length=1)
    blocks: List[ContentBlock] = Field(default_factory=list)

    @field_validator("blocks")
    @classmethod
    def validate_blocks(cls, value: List[ContentBlock]) -> List[ContentBlock]:
        if not value:
            raise ValueError("blocks must contain at least one content block")
        return value


class QAIssue(BaseModel):
    severity: Literal["low", "medium", "high", "critical"]
    category: str = Field(..., min_length=1)
    message: str = Field(..., min_length=1)
    page_number: Optional[int] = Field(default=None, ge=1)
    block_id: Optional[str] = None


class QACheckResult(BaseModel):
    check_name: str = Field(..., min_length=1)
    passed: bool
    issues: List[QAIssue] = Field(default_factory=list)


class QARevisionTarget(BaseModel):
    page_number: int = Field(..., ge=1)
    reason: str = Field(..., min_length=1)
    priority: Literal["low", "medium", "high"] = "medium"


class QAReport(BaseModel):
    project_name: str = Field(..., min_length=1)
    score: int = Field(..., ge=0, le=100)
    overall_status: Literal["passed", "failed", "needs_revision"]
    checks: List[QACheckResult] = Field(default_factory=list)
    revision_targets: List[QARevisionTarget] = Field(default_factory=list)
    summary: str = Field(..., min_length=1)


class MetadataSpec(BaseModel):
    title: str = Field(..., min_length=1)
    subtitle: Optional[str] = None
    description: str = Field(..., min_length=1)
    short_description: Optional[str] = None
    long_description: Optional[str] = None
    keywords: List[str] = Field(default_factory=list)
    categories: List[str] = Field(default_factory=list)
    category_suggestions: List[str] = Field(default_factory=list)
    author_name: str = Field(..., min_length=1)

    @field_validator("keywords", "categories", "category_suggestions")
    @classmethod
    def validate_string_lists(cls, value: List[str]) -> List[str]:
        cleaned = [item.strip() for item in value if item.strip()]
        if not cleaned:
            raise ValueError("list must contain at least one non-empty item")
        return cleaned


class PageReview(BaseModel):
    page_number: int = Field(..., ge=1)
    approved: bool = False
    reviewer_notes: Optional[str] = None


class MetadataReview(BaseModel):
    approved: bool = False
    reviewer_notes: Optional[str] = None
    flagged_fields: List[str] = Field(default_factory=list)

    @field_validator("flagged_fields")
    @classmethod
    def validate_flagged_fields(cls, value: List[str]) -> List[str]:
        return [item.strip() for item in value if item.strip()]


class ProjectReview(BaseModel):
    project_name: str = Field(..., min_length=1)
    overall_status: Literal["pending", "approved", "changes_requested"] = "pending"
    page_reviews: List[PageReview] = Field(default_factory=list)
    metadata_review: Optional[MetadataReview] = None
    final_notes: Optional[str] = None
