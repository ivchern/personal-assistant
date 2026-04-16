"""Setup script for Personal Assistant CLI"""
from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

setup(
    name="personal-assistant-cli",
    version="0.1.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="Личный ассистент для управления задачами, календарем и заметками",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/personal-assistant-cli",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Office/Business :: Scheduling",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=[
        "typer[all]>=0.12.3",
        "rich>=13.7.1",
        "sqlalchemy>=2.0.30",
        "ollama>=0.1.8",
        "google-api-python-client>=2.126.0",
        "google-auth-httplib2>=0.2.0",
        "google-auth-oauthlib>=1.2.0",
        "python-telegram-bot>=21.1.1",
        "schedule>=1.2.1",
        "python-dateutil>=2.9.0",
        "pytz>=2024.1",
        "pydantic>=2.7.1",
        "pydantic-settings>=2.2.1",
        "python-dotenv>=1.0.1",
        "pyyaml>=6.0.1",
    ],
    entry_points={
        "console_scripts": [
            "assistant=src.main:main",
        ],
    },
)
