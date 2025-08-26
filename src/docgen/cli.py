"""
==============================================================================
Document Generation System - Command Line Interface
==============================================================================

Command-line interface for the document generation system. Provides a
user-friendly CLI for generating documents from control files, with options
for validation, verbose output, and custom library paths.

Supports both validation-only mode for testing control files and full
document generation with multiple output formats. Integrates with the
parser, generator, and renderer components to provide a complete
document generation workflow.

Features:
- Control file validation
- Multiple output format generation
- Verbose logging and error reporting
- Library path override capability
- Integration with GitHub Actions workflows

Usage:
    docgen --control path/to/control.yaml --output-dir output/

Written by: Brendan Busch

==============================================================================
"""

from pathlib import Path
import click
from typing import Optional

from .parser import ControlFileParser, ControlFileError
from .generator import DocumentGenerator
from .renderer import RendererFactory


@click.command()
@click.option('--control', '-c', required=True, type=click.Path(exists=True), help='Path to control file')
@click.option('--output-dir', '-o', default='output', type=click.Path(), help='Output directory')
@click.option('--library', '-l', type=click.Path(exists=True), help='Library path (overrides control file setting)')
@click.option('--validate-only', is_flag=True, help='Only validate control file, do not generate')
@click.option('--verbose', '-v', is_flag=True, help='Verbose output')
def main(control: str, output_dir: str, library: Optional[str], validate_only: bool, verbose: bool):
    """Generate documents from control files and markdown libraries."""
    
    try:
        # Parse control file
        if verbose:
            click.echo(f"Parsing control file: {control}")
        
        parser = ControlFileParser(library or "library")
        control_obj = parser.parse(control)
        
        # Override library path if specified
        if library:
            control_obj.library_path = library
        
        # Validate components exist
        if verbose:
            click.echo(f"Validating components in library: {control_obj.library_path}")
        
        parser.validate_components(control_obj)
        
        if validate_only:
            click.echo("✅ Control file is valid")
            return
        
        # Generate document
        if verbose:
            click.echo("Generating document content...")
        
        generator = DocumentGenerator(control_obj.library_path)
        context = generator.generate(control_obj)
        
        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Render all output formats
        generated_files = []
        for output_config in control_obj.outputs:
            if verbose:
                click.echo(f"Rendering {output_config.format} format...")
            
            renderer = RendererFactory.create_renderer(output_config.format)
            output_file = renderer.render(context, output_config, output_path)
            generated_files.append(output_file)
            
            click.echo(f"Generated: {output_file}")
        
        click.echo(f"✅ Successfully generated {len(generated_files)} files")
        
    except ControlFileError as e:
        click.echo(f"❌ Control file error: {e}", err=True)
        raise click.ClickException(str(e))
    except FileNotFoundError as e:
        click.echo(f"❌ File not found: {e}", err=True)
        raise click.ClickException(str(e))
    except Exception as e:
        click.echo(f"❌ Unexpected error: {e}", err=True)
        if verbose:
            raise
        raise click.ClickException(str(e))


if __name__ == '__main__':
    main()