"""
Orbit AI Assistant - Setup Script
Professional package installation configuration
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README for long description
readme_file = Path(__file__).parent / "README.md"
with open(readme_file, "r", encoding="utf-8") as fh:
    long_description = fh.read()

# Read requirements from requirements.txt
requirements_file = Path(__file__).parent / "requirements.txt"
with open(requirements_file, "r", encoding="utf-8") as fh:
    requirements = [
        line.strip() 
        for line in fh 
        if line.strip() and not line.startswith("#")
    ]

# Optional dependencies for advanced features
extras_require = {
    'whisper': [
        'openai-whisper>=20231117',
        'sounddevice>=0.4.6',
        'numpy>=1.24.0',
        'scipy>=1.11.0',
        'torch>=2.0.0',
    ],
    'iot': [
        'paho-mqtt>=1.6.0',
    ],
    'dev': [
        'pytest>=7.0.0',
        'pytest-asyncio>=0.21.0',
        'black>=23.0.0',
        'flake8>=6.0.0',
        'mypy>=1.0.0',
    ],
}

# 'all' includes everything except development tools
extras_require['all'] = (
    extras_require['whisper'] + 
    extras_require['iot']
)

setup(
    name="orbit-ai-assistant",
    version="1.0.0",
    author="Orbit Development Team",
    author_email="dev@orbit-ai.example.com",
    description="Enterprise-grade AI assistant with voice control, automation, and 45+ features",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/orbit",
    
    # Automatically find all packages in Orbit_core
    packages=find_packages(include=['Orbit_core', 'Orbit_core.*']),
    
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Home Automation",
        "Topic :: Office/Business",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: OS Independent",
        "Natural Language :: English",
    ],
    
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require=extras_require,
    
    # Console entry points for command-line usage
    entry_points={
        "console_scripts": [
            "orbit=Orbit_core.bin.orbit:main",
        ],
    },
    
    # Include non-Python files (configs, templates, etc.)
    include_package_data=True,
    package_data={
        'Orbit_core': [
            'actions/comms/config/*.yaml',
            'actions/comms/config/templates/*.txt',
        ],
    },
    
    # Project metadata
    keywords=[
        "ai", "assistant", "automation", "orbit", "ollama", 
        "voice-control", "iot", "productivity", "chatbot",
        "smart-home", "email-automation", "task-management"
    ],
    
    project_urls={
        "Bug Reports": "https://github.com/yourusername/orbit/issues",
        "Documentation": "https://github.com/yourusername/orbit/tree/main/docs",
        "Source": "https://github.com/yourusername/orbit",
    },
    
    # Ensure packages are zipped for distribution
    zip_safe=False,
)
