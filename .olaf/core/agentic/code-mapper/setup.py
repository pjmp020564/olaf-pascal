from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="code-mapper",
    version="0.1.0",
    author="Code Mapper Contributors",
    description="Extract code structure maps using tree-sitter",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/code-mapper",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Code Generators",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.8",
    install_requires=[
        "tree-sitter>=0.21.0",
        "tree-sitter-python>=0.21.0",
        "tree-sitter-javascript>=0.21.0",
        "tree-sitter-typescript>=0.21.0",
        "tree-sitter-go>=0.21.0",
        "tree-sitter-rust>=0.21.0",
        "tree-sitter-java>=0.21.0",
        "tree-sitter-c>=0.21.0",
        "tree-sitter-cpp>=0.21.0",
        "tree-sitter-c-sharp>=0.21.0",
        "tree-sitter-ruby>=0.21.0",
        "tree-sitter-php>=0.21.0",
        "tree-sitter-bash>=0.21.0",
        "pathspec>=0.11.0",
    ],
    entry_points={
        "console_scripts": [
            "code-mapper=code_mapper.main:main",
        ],
    },
)
