# Document Generation Pilot

An automated document generation system based on the Document Components Ontology (DoCO) that creates structured documents from control files and reusable markdown components.

**Author:** Brendan Busch

## Features

- 📄 **Component-based**: Reusable markdown components organized by DoCO ontology
- 🔧 **Template-driven**: Jinja2 templating for dynamic content
- 📋 **YAML Control**: Simple YAML files define document structure
- 🎯 **Multiple Formats**: Generate HTML, PDF, and Markdown outputs
- ⚡ **GitHub Actions**: Automatic generation on control file changes
- ✅ **Validation**: Built-in validation of control files and components

## Quick Start

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   pip install -e .
   ```

2. **Generate a document**:
   ```bash
   PYTHONPATH=src python -m docgen.cli --control controls/example-report.yaml --output-dir output
   ```

3. **Validate only**:
   ```bash
   PYTHONPATH=src python -m docgen.cli --control controls/example-report.yaml --validate-only
   ```

## Project Structure

```
document-generation-pilot/
├── src/docgen/           # Core generation engine
├── library/              # Markdown component library
│   ├── front-matter/     # Abstracts, acknowledgments, etc.
│   ├── body-matter/      # Chapters, sections, paragraphs
│   ├── back-matter/      # Appendices, bibliographies
│   └── components/       # Figures, tables, footnotes
├── controls/             # YAML control files
├── output/              # Generated documents
└── .github/workflows/   # GitHub Actions
```

## Control File Format

```yaml
metadata:
  title: "Document Title"
  authors: ["Author Name"]
  date: "2024-08-26"

structure:
  - name: "Section Name"
    components:
      - type: "section"
        source: "body-matter/sections/intro.md"
        template_vars:
          variable_name: "value"

outputs:
  - format: "pdf"
    filename: "document.pdf"
```

## GitHub Actions

Documents are automatically generated when control files in the `controls/` directory are modified. Generated files are available as workflow artifacts.

## License

MIT License