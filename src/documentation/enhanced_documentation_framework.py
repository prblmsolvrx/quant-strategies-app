# Enhanced Documentation Framework
# Comprehensive documentation system with API docs, guides, and examples

import os
import sys
import json
import yaml
import markdown
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Union, Tuple, Callable
import logging
import time
import threading
from datetime import datetime, timedelta
from enum import Enum
import pickle
from pathlib import Path
import warnings
import asyncio
from concurrent.futures import ThreadPoolExecutor
import queue
from collections import defaultdict, deque
import re
import ast
import inspect
from jinja2 import Template, Environment, FileSystemLoader
import sphinx
from sphinx.application import Sphinx
from sphinx.ext.autodoc import AutodocImporter
import pydoc
import docstring_parser
from docstring_parser import parse
import nbformat
from nbconvert import HTMLExporter, PDFExporter
import webbrowser
import subprocess

# Import enhanced logging system
from ..infrastructure.logging_system import get_logger, log_function_calls, log_performance, LogLevel, AlertType, Alert

warnings.filterwarnings('ignore')

class DocType(Enum):
    """Documentation types"""
    API = "API"
    GUIDE = "GUIDE"
    TUTORIAL = "TUTORIAL"
    EXAMPLE = "EXAMPLE"
    REFERENCE = "REFERENCE"
    CHANGELOG = "CHANGELOG"
    README = "README"
    FAQ = "FAQ"
    GLOSSARY = "GLOSSARY"

class DocFormat(Enum):
    """Documentation formats"""
    MARKDOWN = "MARKDOWN"
    HTML = "HTML"
    PDF = "PDF"
    RST = "RST"
    JSON = "JSON"
    YAML = "YAML"
    XML = "XML"

class DocOutput(Enum):
    """Documentation output formats"""
    STATIC = "STATIC"
    INTERACTIVE = "INTERACTIVE"
    NOTEBOOK = "NOTEBOOK"
    PRESENTATION = "PRESENTATION"

@dataclass
class DocConfig:
    """Documentation configuration"""
    # Basic settings
    title: str = "Documentation"
    description: str = ""
    version: str = "1.0.0"
    author: str = ""
    copyright: str = ""
    
    # Output settings
    output_directory: str = "docs"
    output_format: DocFormat = DocFormat.HTML
    output_type: DocOutput = DocOutput.STATIC
    
    # Styling
    theme: str = "sphinx_rtd_theme"
    css_file: str = ""
    favicon: str = ""
    
    # Content
    include_source: bool = True
    include_examples: bool = True
    include_tests: bool = False
    include_changelog: bool = True
    
    # API documentation
    api_modules: List[str] = field(default_factory=list)
    api_functions: List[str] = field(default_factory=list)
    api_classes: List[str] = field(default_factory=list)
    
    # Examples
    example_files: List[str] = field(default_factory=list)
    example_notebooks: List[str] = field(default_factory=list)
    
    # Navigation
    navigation: Dict[str, List[str]] = field(default_factory=dict)
    sidebar: List[str] = field(default_factory=list)
    
    # Search
    enable_search: bool = True
    search_index: str = "search_index.json"
    
    # Export
    enable_export: bool = True
    export_formats: List[DocFormat] = field(default_factory=lambda: [DocFormat.HTML, DocFormat.PDF])
    
    def validate(self) -> bool:
        """Validate documentation configuration"""
        if not self.title:
            raise ValueError("Title is required")
        
        if not self.version:
            raise ValueError("Version is required")
        
        return True

@dataclass
class DocSection:
    """Documentation section"""
    name: str
    title: str
    content: str
    doc_type: DocType
    format: DocFormat
    metadata: Dict[str, Any] = field(default_factory=dict)
    subsections: List['DocSection'] = field(default_factory=list)
    examples: List[str] = field(default_factory=list)
    references: List[str] = field(default_factory=list)

class BaseDocumentationGenerator(ABC):
    """Base documentation generator"""
    
    def __init__(self, config: DocConfig):
        self.config = config
        self.config.validate()
        
        # Initialize logging
        self.logger = get_logger("DocumentationGenerator")
        
        # Documentation storage
        self.sections = {}
        self.api_docs = {}
        self.examples = {}
        
        # Templates
        self.templates = {}
        self.template_env = None
        
        # Output
        self.output_directory = Path(self.config.output_directory)
        self.output_directory.mkdir(exist_ok=True)
        
        # Performance
        self.performance_metrics = {}
        
        self.logger.info(f"Documentation generator initialized for {self.config.title}")
    
    @abstractmethod
    def generate_docs(self) -> bool:
        """Generate documentation"""
        pass
    
    @abstractmethod
    def generate_api_docs(self) -> bool:
        """Generate API documentation"""
        pass
    
    @abstractmethod
    def generate_examples(self) -> bool:
        """Generate example documentation"""
        pass
    
    def add_section(self, section: DocSection):
        """Add documentation section"""
        try:
            self.sections[section.name] = section
            self.logger.info(f"Section {section.name} added")
        except Exception as e:
            self.logger.error(f"Error adding section: {e}")
    
    def remove_section(self, name: str):
        """Remove documentation section"""
        try:
            if name in self.sections:
                del self.sections[name]
                self.logger.info(f"Section {name} removed")
        except Exception as e:
            self.logger.error(f"Error removing section: {e}")
    
    def generate_index(self) -> str:
        """Generate documentation index"""
        try:
            index_content = f"""# {self.config.title}

{self.config.description}

## Table of Contents

"""
            
            # Add sections to index
            for section_name, section in self.sections.items():
                index_content += f"- [{section.title}]({section_name}.html)\n"
            
            # Add API documentation
            if self.api_docs:
                index_content += "\n## API Documentation\n\n"
                for api_name, api_doc in self.api_docs.items():
                    index_content += f"- [{api_name}](api/{api_name}.html)\n"
            
            # Add examples
            if self.examples:
                index_content += "\n## Examples\n\n"
                for example_name, example_doc in self.examples.items():
                    index_content += f"- [{example_name}](examples/{example_name}.html)\n"
            
            return index_content
            
        except Exception as e:
            self.logger.error(f"Error generating index: {e}")
            return ""
    
    def generate_navigation(self) -> Dict[str, Any]:
        """Generate navigation structure"""
        try:
            navigation = {
                'main': [],
                'api': [],
                'examples': [],
                'guides': []
            }
            
            # Add main sections
            for section_name, section in self.sections.items():
                if section.doc_type == DocType.GUIDE:
                    navigation['guides'].append({
                        'name': section.name,
                        'title': section.title,
                        'url': f"{section_name}.html"
                    })
                else:
                    navigation['main'].append({
                        'name': section.name,
                        'title': section.title,
                        'url': f"{section_name}.html"
                    })
            
            # Add API documentation
            for api_name, api_doc in self.api_docs.items():
                navigation['api'].append({
                    'name': api_name,
                    'title': api_doc.get('title', api_name),
                    'url': f"api/{api_name}.html"
                })
            
            # Add examples
            for example_name, example_doc in self.examples.items():
                navigation['examples'].append({
                    'name': example_name,
                    'title': example_doc.get('title', example_name),
                    'url': f"examples/{example_name}.html"
                })
            
            return navigation
            
        except Exception as e:
            self.logger.error(f"Error generating navigation: {e}")
            return {}
    
    def export_docs(self, format: DocFormat) -> str:
        """Export documentation to specified format"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"documentation_{timestamp}"
            
            if format == DocFormat.HTML:
                return self._export_html(filename)
            elif format == DocFormat.PDF:
                return self._export_pdf(filename)
            elif format == DocFormat.MARKDOWN:
                return self._export_markdown(filename)
            else:
                raise ValueError(f"Unsupported export format: {format}")
                
        except Exception as e:
            self.logger.error(f"Error exporting documentation: {e}")
            return ""
    
    def _export_html(self, filename: str) -> str:
        """Export documentation as HTML"""
        try:
            html_file = self.output_directory / f"{filename}.html"
            
            # Generate HTML content
            html_content = self._generate_html_content()
            
            # Write HTML file
            with open(html_file, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            self.logger.info(f"HTML documentation exported to {html_file}")
            return str(html_file)
            
        except Exception as e:
            self.logger.error(f"Error exporting HTML: {e}")
            return ""
    
    def _export_pdf(self, filename: str) -> str:
        """Export documentation as PDF"""
        try:
            pdf_file = self.output_directory / f"{filename}.pdf"
            
            # Generate PDF content
            pdf_content = self._generate_pdf_content()
            
            # Write PDF file
            with open(pdf_file, 'wb') as f:
                f.write(pdf_content)
            
            self.logger.info(f"PDF documentation exported to {pdf_file}")
            return str(pdf_file)
            
        except Exception as e:
            self.logger.error(f"Error exporting PDF: {e}")
            return ""
    
    def _export_markdown(self, filename: str) -> str:
        """Export documentation as Markdown"""
        try:
            md_file = self.output_directory / f"{filename}.md"
            
            # Generate Markdown content
            md_content = self._generate_markdown_content()
            
            # Write Markdown file
            with open(md_file, 'w', encoding='utf-8') as f:
                f.write(md_content)
            
            self.logger.info(f"Markdown documentation exported to {md_file}")
            return str(md_file)
            
        except Exception as e:
            self.logger.error(f"Error exporting Markdown: {e}")
            return ""
    
    def _generate_html_content(self) -> str:
        """Generate HTML content"""
        try:
            html_template = """
            <!DOCTYPE html>
            <html>
            <head>
                <title>{{ title }}</title>
                <meta charset="utf-8">
                <meta name="viewport" content="width=device-width, initial-scale=1">
                <style>
                    body { font-family: Arial, sans-serif; margin: 20px; }
                    .header { background-color: #f0f0f0; padding: 20px; border-radius: 5px; }
                    .content { margin: 20px 0; }
                    .section { margin: 20px 0; padding: 20px; border: 1px solid #ddd; border-radius: 5px; }
                    .code { background-color: #f5f5f5; padding: 10px; border-radius: 3px; font-family: monospace; }
                    .navigation { background-color: #e0e0e0; padding: 10px; border-radius: 3px; }
                </style>
            </head>
            <body>
                <div class="header">
                    <h1>{{ title }}</h1>
                    <p>{{ description }}</p>
                </div>
                
                <div class="navigation">
                    <h3>Navigation</h3>
                    <ul>
                        {% for item in navigation %}
                        <li><a href="{{ item.url }}">{{ item.title }}</a></li>
                        {% endfor %}
                    </ul>
                </div>
                
                <div class="content">
                    {% for section in sections %}
                    <div class="section">
                        <h2>{{ section.title }}</h2>
                        <div>{{ section.content | safe }}</div>
                    </div>
                    {% endfor %}
                </div>
            </body>
            </html>
            """
            
            template = Template(html_template)
            
            # Prepare template data
            template_data = {
                'title': self.config.title,
                'description': self.config.description,
                'navigation': self.generate_navigation()['main'],
                'sections': list(self.sections.values())
            }
            
            return template.render(**template_data)
            
        except Exception as e:
            self.logger.error(f"Error generating HTML content: {e}")
            return ""
    
    def _generate_pdf_content(self) -> bytes:
        """Generate PDF content"""
        try:
            # This would implement PDF generation
            # For now, return empty bytes as placeholder
            return b""
            
        except Exception as e:
            self.logger.error(f"Error generating PDF content: {e}")
            return b""
    
    def _generate_markdown_content(self) -> str:
        """Generate Markdown content"""
        try:
            md_content = f"# {self.config.title}\n\n{self.config.description}\n\n"
            
            # Add sections
            for section_name, section in self.sections.items():
                md_content += f"## {section.title}\n\n{section.content}\n\n"
            
            return md_content
            
        except Exception as e:
            self.logger.error(f"Error generating Markdown content: {e}")
            return ""

class SphinxDocumentationGenerator(BaseDocumentationGenerator):
    """Sphinx-based documentation generator"""
    
    def __init__(self, config: DocConfig):
        super().__init__(config)
        
        # Initialize Sphinx
        self.sphinx_app = None
        self.sphinx_config = {}
    
    def generate_docs(self) -> bool:
        """Generate documentation using Sphinx"""
        try:
            # Create Sphinx configuration
            self._create_sphinx_config()
            
            # Initialize Sphinx application
            self.sphinx_app = Sphinx(
                srcdir=str(self.output_directory),
                confdir=str(self.output_directory),
                outdir=str(self.output_directory / "build"),
                doctreedir=str(self.output_directory / "build" / "doctrees"),
                buildername="html",
                confoverrides=self.sphinx_config
            )
            
            # Build documentation
            self.sphinx_app.build()
            
            self.logger.info("Sphinx documentation generated")
            return True
            
        except Exception as e:
            self.logger.error(f"Error generating Sphinx documentation: {e}")
            return False
    
    def generate_api_docs(self) -> bool:
        """Generate API documentation using Sphinx autodoc"""
        try:
            # Generate API documentation for each module
            for module_name in self.config.api_modules:
                self._generate_module_docs(module_name)
            
            self.logger.info("API documentation generated")
            return True
            
        except Exception as e:
            self.logger.error(f"Error generating API documentation: {e}")
            return False
    
    def generate_examples(self) -> bool:
        """Generate example documentation"""
        try:
            # Generate example documentation
            for example_file in self.config.example_files:
                self._generate_example_docs(example_file)
            
            # Generate notebook documentation
            for notebook_file in self.config.example_notebooks:
                self._generate_notebook_docs(notebook_file)
            
            self.logger.info("Example documentation generated")
            return True
            
        except Exception as e:
            self.logger.error(f"Error generating example documentation: {e}")
            return False
    
    def _create_sphinx_config(self):
        """Create Sphinx configuration"""
        try:
            self.sphinx_config = {
                'project': self.config.title,
                'copyright': self.config.copyright,
                'author': self.config.author,
                'version': self.config.version,
                'release': self.config.version,
                'extensions': [
                    'sphinx.ext.autodoc',
                    'sphinx.ext.viewcode',
                    'sphinx.ext.napoleon',
                    'sphinx.ext.intersphinx',
                    'sphinx.ext.todo',
                    'sphinx.ext.coverage',
                    'sphinx.ext.mathjax',
                    'sphinx.ext.ifconfig',
                    'sphinx.ext.githubpages'
                ],
                'html_theme': self.config.theme,
                'html_static_path': ['_static'],
                'html_sidebars': {
                    '**': [
                        'relations.html',
                        'sourcelink.html',
                        'searchbox.html'
                    ]
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error creating Sphinx configuration: {e}")
    
    def _generate_module_docs(self, module_name: str):
        """Generate documentation for a module"""
        try:
            # Import module
            module = __import__(module_name)
            
            # Generate documentation for classes
            for name, obj in inspect.getmembers(module):
                if inspect.isclass(obj):
                    self._generate_class_docs(module_name, name, obj)
                elif inspect.isfunction(obj):
                    self._generate_function_docs(module_name, name, obj)
            
        except Exception as e:
            self.logger.error(f"Error generating module docs for {module_name}: {e}")
    
    def _generate_class_docs(self, module_name: str, class_name: str, class_obj: type):
        """Generate documentation for a class"""
        try:
            # Get class docstring
            docstring = inspect.getdoc(class_obj)
            if not docstring:
                docstring = f"Class {class_name}"
            
            # Parse docstring
            parsed_doc = parse(docstring)
            
            # Create documentation content
            content = f"""# {class_name}

{parsed_doc.short_description}

## Description

{parsed_doc.long_description or ''}

## Methods

"""
            
            # Add method documentation
            for method_name, method in inspect.getmembers(class_obj, inspect.isfunction):
                if not method_name.startswith('_'):
                    method_doc = inspect.getdoc(method)
                    if method_doc:
                        content += f"### {method_name}\n\n{method_doc}\n\n"
            
            # Store API documentation
            self.api_docs[f"{module_name}.{class_name}"] = {
                'title': class_name,
                'content': content,
                'type': 'class',
                'module': module_name
            }
            
        except Exception as e:
            self.logger.error(f"Error generating class docs for {class_name}: {e}")
    
    def _generate_function_docs(self, module_name: str, function_name: str, function_obj: Callable):
        """Generate documentation for a function"""
        try:
            # Get function docstring
            docstring = inspect.getdoc(function_obj)
            if not docstring:
                docstring = f"Function {function_name}"
            
            # Parse docstring
            parsed_doc = parse(docstring)
            
            # Get function signature
            signature = inspect.signature(function_obj)
            
            # Create documentation content
            content = f"""# {function_name}

{parsed_doc.short_description}

## Description

{parsed_doc.long_description or ''}

## Parameters

"""
            
            # Add parameter documentation
            for param_name, param in signature.parameters.items():
                param_doc = next((p.description for p in parsed_doc.params if p.arg_name == param_name), '')
                content += f"- **{param_name}**: {param_doc}\n"
            
            # Add return documentation
            if parsed_doc.returns:
                content += f"\n## Returns\n\n{parsed_doc.returns.description}\n"
            
            # Store API documentation
            self.api_docs[f"{module_name}.{function_name}"] = {
                'title': function_name,
                'content': content,
                'type': 'function',
                'module': module_name
            }
            
        except Exception as e:
            self.logger.error(f"Error generating function docs for {function_name}: {e}")
    
    def _generate_example_docs(self, example_file: str):
        """Generate documentation for an example file"""
        try:
            # Read example file
            with open(example_file, 'r') as f:
                example_content = f.read()
            
            # Extract example name
            example_name = Path(example_file).stem
            
            # Create documentation content
            content = f"""# {example_name}

## Example Code

```python
{example_content}
```

## Description

This example demonstrates how to use the {example_name} functionality.

## Usage

1. Copy the code above
2. Save it to a Python file
3. Run the file to see the example in action

## Output

The example will produce the following output:

```
[Example output would be shown here]
```
"""
            
            # Store example documentation
            self.examples[example_name] = {
                'title': example_name,
                'content': content,
                'type': 'example',
                'file': example_file
            }
            
        except Exception as e:
            self.logger.error(f"Error generating example docs for {example_file}: {e}")
    
    def _generate_notebook_docs(self, notebook_file: str):
        """Generate documentation for a Jupyter notebook"""
        try:
            # Read notebook file
            with open(notebook_file, 'r') as f:
                notebook_content = f.read()
            
            # Parse notebook
            notebook = nbformat.reads(notebook_content, as_version=4)
            
            # Extract notebook name
            notebook_name = Path(notebook_file).stem
            
            # Create documentation content
            content = f"""# {notebook_name}

## Notebook Content

"""
            
            # Add notebook cells
            for cell in notebook.cells:
                if cell.cell_type == 'markdown':
                    content += f"{cell.source}\n\n"
                elif cell.cell_type == 'code':
                    content += f"```python\n{cell.source}\n```\n\n"
            
            # Store example documentation
            self.examples[notebook_name] = {
                'title': notebook_name,
                'content': content,
                'type': 'notebook',
                'file': notebook_file
            }
            
        except Exception as e:
            self.logger.error(f"Error generating notebook docs for {notebook_file}: {e}")

class MarkdownDocumentationGenerator(BaseDocumentationGenerator):
    """Markdown-based documentation generator"""
    
    def __init__(self, config: DocConfig):
        super().__init__(config)
        
        # Initialize Markdown
        self.md = markdown.Markdown(extensions=['codehilite', 'fenced_code', 'tables'])
    
    def generate_docs(self) -> bool:
        """Generate documentation using Markdown"""
        try:
            # Generate main documentation
            self._generate_main_docs()
            
            # Generate API documentation
            self._generate_api_docs()
            
            # Generate example documentation
            self._generate_example_docs()
            
            self.logger.info("Markdown documentation generated")
            return True
            
        except Exception as e:
            self.logger.error(f"Error generating Markdown documentation: {e}")
            return False
    
    def generate_api_docs(self) -> bool:
        """Generate API documentation"""
        try:
            # Generate API documentation for each module
            for module_name in self.config.api_modules:
                self._generate_module_docs(module_name)
            
            self.logger.info("API documentation generated")
            return True
            
        except Exception as e:
            self.logger.error(f"Error generating API documentation: {e}")
            return False
    
    def generate_examples(self) -> bool:
        """Generate example documentation"""
        try:
            # Generate example documentation
            for example_file in self.config.example_files:
                self._generate_example_docs(example_file)
            
            # Generate notebook documentation
            for notebook_file in self.config.example_notebooks:
                self._generate_notebook_docs(notebook_file)
            
            self.logger.info("Example documentation generated")
            return True
            
        except Exception as e:
            self.logger.error(f"Error generating example documentation: {e}")
            return False
    
    def _generate_main_docs(self):
        """Generate main documentation"""
        try:
            # Generate index
            index_content = self.generate_index()
            
            # Write index file
            index_file = self.output_directory / "index.md"
            with open(index_file, 'w', encoding='utf-8') as f:
                f.write(index_content)
            
            # Generate section files
            for section_name, section in self.sections.items():
                section_file = self.output_directory / f"{section_name}.md"
                with open(section_file, 'w', encoding='utf-8') as f:
                    f.write(f"# {section.title}\n\n{section.content}")
            
        except Exception as e:
            self.logger.error(f"Error generating main docs: {e}")
    
    def _generate_api_docs(self):
        """Generate API documentation"""
        try:
            # Create API directory
            api_dir = self.output_directory / "api"
            api_dir.mkdir(exist_ok=True)
            
            # Generate API documentation for each module
            for module_name in self.config.api_modules:
                self._generate_module_docs(module_name)
            
        except Exception as e:
            self.logger.error(f"Error generating API docs: {e}")
    
    def _generate_example_docs(self):
        """Generate example documentation"""
        try:
            # Create examples directory
            examples_dir = self.output_directory / "examples"
            examples_dir.mkdir(exist_ok=True)
            
            # Generate example documentation
            for example_file in self.config.example_files:
                self._generate_example_docs(example_file)
            
            # Generate notebook documentation
            for notebook_file in self.config.example_notebooks:
                self._generate_notebook_docs(notebook_file)
            
        except Exception as e:
            self.logger.error(f"Error generating example docs: {e}")
    
    def _generate_module_docs(self, module_name: str):
        """Generate documentation for a module"""
        try:
            # Import module
            module = __import__(module_name)
            
            # Create module documentation
            module_doc = f"# {module_name}\n\n"
            
            # Get module docstring
            module_docstring = inspect.getdoc(module)
            if module_docstring:
                module_doc += f"{module_docstring}\n\n"
            
            # Generate documentation for classes
            for name, obj in inspect.getmembers(module):
                if inspect.isclass(obj):
                    module_doc += self._generate_class_docs(module_name, name, obj)
                elif inspect.isfunction(obj):
                    module_doc += self._generate_function_docs(module_name, name, obj)
            
            # Write module documentation
            module_file = self.output_directory / "api" / f"{module_name}.md"
            with open(module_file, 'w', encoding='utf-8') as f:
                f.write(module_doc)
            
        except Exception as e:
            self.logger.error(f"Error generating module docs for {module_name}: {e}")
    
    def _generate_class_docs(self, module_name: str, class_name: str, class_obj: type) -> str:
        """Generate documentation for a class"""
        try:
            # Get class docstring
            docstring = inspect.getdoc(class_obj)
            if not docstring:
                docstring = f"Class {class_name}"
            
            # Parse docstring
            parsed_doc = parse(docstring)
            
            # Create documentation content
            content = f"""## {class_name}

{parsed_doc.short_description}

### Description

{parsed_doc.long_description or ''}

### Methods

"""
            
            # Add method documentation
            for method_name, method in inspect.getmembers(class_obj, inspect.isfunction):
                if not method_name.startswith('_'):
                    method_doc = inspect.getdoc(method)
                    if method_doc:
                        content += f"#### {method_name}\n\n{method_doc}\n\n"
            
            return content
            
        except Exception as e:
            self.logger.error(f"Error generating class docs for {class_name}: {e}")
            return ""
    
    def _generate_function_docs(self, module_name: str, function_name: str, function_obj: Callable) -> str:
        """Generate documentation for a function"""
        try:
            # Get function docstring
            docstring = inspect.getdoc(function_obj)
            if not docstring:
                docstring = f"Function {function_name}"
            
            # Parse docstring
            parsed_doc = parse(docstring)
            
            # Get function signature
            signature = inspect.signature(function_obj)
            
            # Create documentation content
            content = f"""## {function_name}

{parsed_doc.short_description}

### Description

{parsed_doc.long_description or ''}

### Parameters

"""
            
            # Add parameter documentation
            for param_name, param in signature.parameters.items():
                param_doc = next((p.description for p in parsed_doc.params if p.arg_name == param_name), '')
                content += f"- **{param_name}**: {param_doc}\n"
            
            # Add return documentation
            if parsed_doc.returns:
                content += f"\n### Returns\n\n{parsed_doc.returns.description}\n"
            
            return content
            
        except Exception as e:
            self.logger.error(f"Error generating function docs for {function_name}: {e}")
            return ""
    
    def _generate_example_docs(self, example_file: str):
        """Generate documentation for an example file"""
        try:
            # Read example file
            with open(example_file, 'r') as f:
                example_content = f.read()
            
            # Extract example name
            example_name = Path(example_file).stem
            
            # Create documentation content
            content = f"""# {example_name}

## Example Code

```python
{example_content}
```

## Description

This example demonstrates how to use the {example_name} functionality.

## Usage

1. Copy the code above
2. Save it to a Python file
3. Run the file to see the example in action

## Output

The example will produce the following output:

```
[Example output would be shown here]
```
"""
            
            # Write example documentation
            example_file_path = self.output_directory / "examples" / f"{example_name}.md"
            with open(example_file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
        except Exception as e:
            self.logger.error(f"Error generating example docs for {example_file}: {e}")
    
    def _generate_notebook_docs(self, notebook_file: str):
        """Generate documentation for a Jupyter notebook"""
        try:
            # Read notebook file
            with open(notebook_file, 'r') as f:
                notebook_content = f.read()
            
            # Parse notebook
            notebook = nbformat.reads(notebook_content, as_version=4)
            
            # Extract notebook name
            notebook_name = Path(notebook_file).stem
            
            # Create documentation content
            content = f"""# {notebook_name}

## Notebook Content

"""
            
            # Add notebook cells
            for cell in notebook.cells:
                if cell.cell_type == 'markdown':
                    content += f"{cell.source}\n\n"
                elif cell.cell_type == 'code':
                    content += f"```python\n{cell.source}\n```\n\n"
            
            # Write notebook documentation
            notebook_file_path = self.output_directory / "examples" / f"{notebook_name}.md"
            with open(notebook_file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
        except Exception as e:
            self.logger.error(f"Error generating notebook docs for {notebook_file}: {e}")

class DocumentationManager:
    """Documentation manager for multiple generators"""
    
    def __init__(self):
        self.generators = {}
        self.logger = get_logger("DocumentationManager")
    
    def add_generator(self, name: str, generator: BaseDocumentationGenerator):
        """Add documentation generator to manager"""
        try:
            self.generators[name] = generator
            self.logger.info(f"Documentation generator {name} added to manager")
        except Exception as e:
            self.logger.error(f"Error adding documentation generator: {e}")
    
    def remove_generator(self, name: str):
        """Remove documentation generator from manager"""
        try:
            if name in self.generators:
                del self.generators[name]
                self.logger.info(f"Documentation generator {name} removed from manager")
        except Exception as e:
            self.logger.error(f"Error removing documentation generator: {e}")
    
    def generate_all_docs(self) -> Dict[str, bool]:
        """Generate documentation using all generators"""
        try:
            results = {}
            
            for name, generator in self.generators.items():
                try:
                    result = generator.generate_docs()
                    results[name] = result
                except Exception as e:
                    self.logger.error(f"Error generating docs with {name}: {e}")
                    results[name] = False
            
            return results
            
        except Exception as e:
            self.logger.error(f"Error generating all docs: {e}")
            return {}
    
    def export_all_docs(self, format: DocFormat) -> Dict[str, str]:
        """Export documentation from all generators"""
        try:
            results = {}
            
            for name, generator in self.generators.items():
                try:
                    result = generator.export_docs(format)
                    results[name] = result
                except Exception as e:
                    self.logger.error(f"Error exporting docs from {name}: {e}")
                    results[name] = ""
            
            return results
            
        except Exception as e:
            self.logger.error(f"Error exporting all docs: {e}")
            return {}

# Export main classes
__all__ = [
    'BaseDocumentationGenerator',
    'SphinxDocumentationGenerator',
    'MarkdownDocumentationGenerator',
    'DocumentationManager',
    'DocConfig',
    'DocSection',
    'DocType',
    'DocFormat',
    'DocOutput'
]
