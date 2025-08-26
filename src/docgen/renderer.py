"""
==============================================================================
Document Generation System - Output Renderers
==============================================================================

Multi-format output renderers that convert processed document content into
final output formats. Supports HTML, PDF, and Markdown generation with
customizable templates and styling.

The renderer system uses a factory pattern to create format-specific
renderers, each handling the unique requirements of their output format.
HTML rendering supports custom CSS, PDF generation uses WeasyPrint,
and Markdown output creates consolidated single-file documents.

Classes:
- BaseRenderer: Abstract base class for all renderers
- HTMLRenderer: Generates HTML with CSS styling support
- PDFRenderer: Creates PDF documents via HTML intermediate
- MarkdownRenderer: Produces consolidated Markdown output
- RendererFactory: Factory for creating format-specific renderers

Written by: Brendan Busch

==============================================================================
"""

from pathlib import Path
from typing import Dict, Any, Optional
from abc import ABC, abstractmethod
import weasyprint
from jinja2 import Environment, DictLoader

from .schemas import OutputConfig, OutputFormat


class BaseRenderer(ABC):
    """Base class for document renderers."""
    
    @abstractmethod
    def render(self, context: Dict[str, Any], output_config: OutputConfig, output_dir: Path) -> Path:
        """Render document to specified format."""
        pass


class HTMLRenderer(BaseRenderer):
    """Renderer for HTML output."""
    
    def __init__(self):
        self.default_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ metadata.title }}</title>
    {% if css_content %}
    <style>
        {{ css_content }}
    </style>
    {% endif %}
</head>
<body>
    <header>
        <h1>{{ metadata.title }}</h1>
        {% if metadata.authors %}
        <div class="authors">
            {% for author in metadata.authors %}
            <span class="author">{{ author }}</span>{% if not loop.last %}, {% endif %}
            {% endfor %}
        </div>
        {% endif %}
        {% if metadata.date %}
        <div class="date">{{ metadata.date }}</div>
        {% endif %}
    </header>
    
    <main>
        {% for section in content %}
        <section class="document-section">
            <h2>{{ section.name }}</h2>
            
            {% for component in section.components %}
            <div class="component component-{{ component.type }}">
                {{ component.html_content | safe }}
            </div>
            {% endfor %}
            
            {% for subsection in section.subsections %}
            {% include 'subsection.html' %}
            {% endfor %}
        </section>
        {% endfor %}
    </main>
</body>
</html>
        """
        
        self.subsection_template = """
<section class="document-subsection">
    <h3>{{ subsection.name }}</h3>
    
    {% for component in subsection.components %}
    <div class="component component-{{ component.type }}">
        {{ component.html_content | safe }}
    </div>
    {% endfor %}
    
    {% for sub in subsection.subsections %}
    {% set subsection = sub %}
    {% include 'subsection.html' %}
    {% endfor %}
</section>
        """
    
    def render(self, context: Dict[str, Any], output_config: OutputConfig, output_dir: Path) -> Path:
        """Render document as HTML."""
        template_content = self.default_template
        
        # Load custom template if specified
        if output_config.template:
            template_path = Path(output_config.template)
            if template_path.exists():
                with open(template_path, 'r', encoding='utf-8') as f:
                    template_content = f.read()
        
        # Load CSS if specified
        css_content = ""
        if output_config.css_file:
            css_path = Path(output_config.css_file)
            if css_path.exists():
                with open(css_path, 'r', encoding='utf-8') as f:
                    css_content = f.read()
        
        # Setup Jinja2 environment
        templates = {
            'main.html': template_content,
            'subsection.html': self.subsection_template
        }
        env = Environment(loader=DictLoader(templates))
        template = env.get_template('main.html')
        
        # Render HTML
        html_content = template.render(
            **context,
            css_content=css_content
        )
        
        # Write to file
        filename = output_config.filename or f"{context['metadata']['title'].replace(' ', '_')}.html"
        output_path = output_dir / filename
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return output_path


class PDFRenderer(BaseRenderer):
    """Renderer for PDF output."""
    
    def render(self, context: Dict[str, Any], output_config: OutputConfig, output_dir: Path) -> Path:
        """Render document as PDF."""
        try:
            # Create temporary HTML config for intermediate file
            from copy import deepcopy
            html_config = deepcopy(output_config)
            html_config.filename = "temp_for_pdf.html"
            
            # First render as HTML
            html_renderer = HTMLRenderer()
            html_path = html_renderer.render(context, html_config, output_dir)
            
            # Convert HTML to PDF
            filename = output_config.filename or f"{context['metadata']['title'].replace(' ', '_')}.pdf"
            pdf_path = output_dir / filename
            
            # Generate PDF from HTML
            weasyprint.HTML(filename=str(html_path)).write_pdf(str(pdf_path))
            
            # Clean up temporary HTML file
            html_path.unlink()
            
            return pdf_path
        except Exception as e:
            print(f"Warning: PDF generation failed: {e}")
            print("Continuing with other formats...")
            # Return a dummy path to indicate failure
            return output_dir / "pdf_generation_failed.txt"


class MarkdownRenderer(BaseRenderer):
    """Renderer for Markdown output."""
    
    def render(self, context: Dict[str, Any], output_config: OutputConfig, output_dir: Path) -> Path:
        """Render document as consolidated Markdown."""
        content_parts = []
        
        # Add metadata header
        metadata = context['metadata']
        content_parts.append(f"# {metadata['title']}")
        
        if metadata.get('authors'):
            authors_str = ', '.join(metadata['authors'])
            content_parts.append(f"**Authors:** {authors_str}")
        
        if metadata.get('date'):
            content_parts.append(f"**Date:** {metadata['date']}")
        
        content_parts.append("")  # Empty line
        
        # Process sections
        for section in context['content']:
            content_parts.append(f"## {section['name']}")
            content_parts.append("")
            
            # Add components
            for component in section['components']:
                content_parts.append(component['raw_content'])
                content_parts.append("")
            
            # Add subsections
            self._process_subsections(section['subsections'], content_parts, level=3)
        
        # Join all content
        markdown_content = "\n".join(content_parts)
        
        # Write to file
        filename = output_config.filename or f"{metadata['title'].replace(' ', '_')}.md"
        output_path = output_dir / filename
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        
        return output_path
    
    def _process_subsections(self, subsections, content_parts, level):
        """Recursively process subsections."""
        header_prefix = "#" * level
        
        for subsection in subsections:
            content_parts.append(f"{header_prefix} {subsection['name']}")
            content_parts.append("")
            
            for component in subsection['components']:
                content_parts.append(component['raw_content'])
                content_parts.append("")
            
            if subsection['subsections']:
                self._process_subsections(subsection['subsections'], content_parts, level + 1)


class RendererFactory:
    """Factory for creating renderers based on output format."""
    
    _renderers = {
        OutputFormat.HTML: HTMLRenderer,
        OutputFormat.PDF: PDFRenderer,
        OutputFormat.MARKDOWN: MarkdownRenderer,
    }
    
    @classmethod
    def create_renderer(cls, format_type: OutputFormat) -> BaseRenderer:
        """Create a renderer for the specified format."""
        if format_type not in cls._renderers:
            raise ValueError(f"Unsupported output format: {format_type}")
        
        return cls._renderers[format_type]()