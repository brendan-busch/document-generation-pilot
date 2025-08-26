from setuptools import setup, find_packages

setup(
    name="docgen",
    version="0.1.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "pyyaml>=6.0",
        "jinja2>=3.1.0",
        "markdown>=3.5.0",
        "pydantic>=2.0.0",
        "click>=8.0.0",
        "weasyprint>=60.0",
        "python-frontmatter>=1.0.0",
    ],
    entry_points={
        "console_scripts": [
            "docgen=docgen.cli:main",
        ],
    },
)