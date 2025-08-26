"""
==============================================================================
Document Generation System - Data Schemas
==============================================================================

Pydantic data models and schemas for validating and parsing document generation
control files. Defines the structure for document metadata, components,
sections, and output configurations.

Based on the Document Components Ontology (DoCO) specification for proper
document structure representation.

Classes:
- DocumentMetadata: Document-level metadata (title, authors, etc.)
- ComponentReference: Reference to a library component
- DocumentSection: Hierarchical document sections
- OutputConfig: Output format configuration
- ControlFile: Main control file schema

Written by: Brendan Busch

==============================================================================
"""

from typing import List, Optional, Dict, Any
from enum import Enum
from pydantic import BaseModel, Field


class OutputFormat(str, Enum):
    HTML = "html"
    PDF = "pdf"
    MARKDOWN = "markdown"


class ComponentType(str, Enum):
    FRONT_MATTER = "front-matter"
    BODY_MATTER = "body-matter"
    BACK_MATTER = "back-matter"
    CHAPTER = "chapter"
    SECTION = "section"
    PARAGRAPH = "paragraph"
    FIGURE = "figure"
    TABLE = "table"
    FOOTNOTE = "footnote"
    ABSTRACT = "abstract"
    ACKNOWLEDGMENT = "acknowledgment"
    APPENDIX = "appendix"
    BIBLIOGRAPHY = "bibliography"


class DocumentMetadata(BaseModel):
    title: str
    authors: List[str] = Field(default_factory=list)
    date: Optional[str] = None
    version: Optional[str] = None
    abstract: Optional[str] = None
    keywords: List[str] = Field(default_factory=list)


class ComponentReference(BaseModel):
    type: ComponentType
    source: str
    template_vars: Dict[str, Any] = Field(default_factory=dict)
    order: Optional[int] = None


class DocumentSection(BaseModel):
    name: str
    components: List[ComponentReference]
    subsections: List["DocumentSection"] = Field(default_factory=list)


class OutputConfig(BaseModel):
    format: OutputFormat
    filename: Optional[str] = None
    template: Optional[str] = None
    css_file: Optional[str] = None


class ControlFile(BaseModel):
    metadata: DocumentMetadata
    structure: List[DocumentSection]
    outputs: List[OutputConfig]
    library_path: str = Field(default="library")
    
    model_config = {"extra": "allow"}


DocumentSection.model_rebuild()