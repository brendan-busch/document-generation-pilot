"""
==============================================================================
Document Generation System - Control File Parser
==============================================================================

Parses and validates YAML control files that define document structure and
configuration. Handles validation of file syntax, component references,
and library path verification.

The parser ensures all referenced components exist in the library before
document generation begins, providing early error detection and helpful
feedback for configuration issues.

Classes:
- ControlFileParser: Main parsing and validation logic
- ControlFileError: Custom exception for parsing errors

Written by: Brendan Busch

==============================================================================
"""

from pathlib import Path
from typing import Union
import yaml
from pydantic import ValidationError

from .schemas import ControlFile


class ControlFileError(Exception):
    """Exception raised for control file parsing errors."""
    pass


class ControlFileParser:
    """Parser for YAML control files."""
    
    def __init__(self, library_root: Union[str, Path] = "library"):
        self.library_root = Path(library_root)
    
    def parse(self, control_file_path: Union[str, Path]) -> ControlFile:
        """Parse a control file and return a validated ControlFile object."""
        control_path = Path(control_file_path)
        
        if not control_path.exists():
            raise ControlFileError(f"Control file not found: {control_path}")
        
        try:
            with open(control_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
        except yaml.YAMLError as e:
            raise ControlFileError(f"Invalid YAML in control file: {e}")
        
        # Set default library path if not specified
        if 'library_path' not in data:
            data['library_path'] = str(self.library_root)
        
        try:
            return ControlFile(**data)
        except ValidationError as e:
            raise ControlFileError(f"Invalid control file structure: {e}")
    
    def validate_components(self, control: ControlFile) -> None:
        """Validate that all referenced components exist in the library."""
        library_path = Path(control.library_path)
        
        if not library_path.exists():
            raise ControlFileError(f"Library path does not exist: {library_path}")
        
        def check_section(section):
            for component in section.components:
                component_path = library_path / component.source
                if not component_path.exists():
                    raise ControlFileError(
                        f"Component not found: {component_path} (referenced in section '{section.name}')"
                    )
            
            for subsection in section.subsections:
                check_section(subsection)
        
        for section in control.structure:
            check_section(section)