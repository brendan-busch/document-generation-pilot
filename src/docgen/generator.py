"""
==============================================================================
Document Generation System - Core Generator Engine
==============================================================================

The main document generation engine that processes control files and assembles
documents from markdown components. Handles component loading, template
rendering with Jinja2, and markdown-to-HTML conversion.

Supports hierarchical document structures following the DoCO ontology,
with recursive processing of sections and subsections. Components can
include frontmatter metadata and template variables for dynamic content.

Classes:
- DocumentGenerator: Main generation engine

Features:
- Markdown processing with extensions (tables, code highlighting, TOC)
- Jinja2 template rendering for dynamic content
- Frontmatter metadata extraction
- Hierarchical section processing

Written by: Brendan Busch

==============================================================================
"""

from pathlib import Path
from typing import Dict, Any, List
import markdown
import frontmatter
from jinja2 import Environment, FileSystemLoader, Template

from .schemas import ControlFile, DocumentSection, ComponentReference


class DocumentGenerator:
    """Main document generation engine."""
    
    def __init__(self, library_path: Path):
        self.library_path = Path(library_path)
        self.jinja_env = Environment(
            loader=FileSystemLoader(str(self.library_path)),
            trim_blocks=True,
            lstrip_blocks=True
        )
        self.markdown_processor = markdown.Markdown(extensions=[
            'meta', 'toc', 'tables', 'fenced_code', 'codehilite'
        ])
    
    def generate(self, control: ControlFile) -> Dict[str, str]:
        """Generate document content from control file."""
        self.library_path = Path(control.library_path)
        self.jinja_env = Environment(
            loader=FileSystemLoader(str(self.library_path)),
            trim_blocks=True,
            lstrip_blocks=True
        )
        
        # Build document structure
        document_content = self._build_document_structure(control)
        
        # Apply global metadata
        context = {
            'metadata': control.metadata.model_dump(),
            'content': document_content
        }
        
        return context
    
    def _build_document_structure(self, control: ControlFile) -> List[Dict[str, Any]]:
        """Build the hierarchical document structure."""
        sections = []
        
        for section in control.structure:
            section_data = self._process_section(section)
            sections.append(section_data)
        
        return sections
    
    def _process_section(self, section: DocumentSection) -> Dict[str, Any]:
        """Process a document section and its components."""
        section_data = {
            'name': section.name,
            'components': [],
            'subsections': []
        }
        
        # Process components
        for component in section.components:
            component_data = self._process_component(component)
            section_data['components'].append(component_data)
        
        # Process subsections recursively
        for subsection in section.subsections:
            subsection_data = self._process_section(subsection)
            section_data['subsections'].append(subsection_data)
        
        return section_data
    
    def _process_component(self, component: ComponentReference) -> Dict[str, Any]:
        """Process a single component and render its content."""
        component_path = self.library_path / component.source
        
        if not component_path.exists():
            raise FileNotFoundError(f"Component not found: {component_path}")
        
        # Read component file
        with open(component_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Parse frontmatter if present
        post = frontmatter.loads(content)
        raw_content = post.content
        metadata = post.metadata
        
        # Apply Jinja2 templating if variables provided
        if component.template_vars:
            template = Template(raw_content)
            raw_content = template.render(**component.template_vars)
        
        # Convert markdown to HTML
        html_content = self.markdown_processor.convert(raw_content)
        
        return {
            'type': component.type,
            'source': component.source,
            'metadata': metadata,
            'raw_content': raw_content,
            'html_content': html_content,
            'template_vars': component.template_vars,
            'order': component.order or 0
        }