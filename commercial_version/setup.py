from setuptools import setup, find_packages

setup(
    name="hh-job-scraper-pro",
    version="1.0.0",
    description="Professional HH.ru job scraper with license system",
    author="Your Name",
    author_email="your@email.com",
    packages=find_packages(),
    install_requires=[
        "requests>=2.31.0",
        "beautifulsoup4>=4.12.0",
        "fake-useragent>=1.4.0",
        "openpyxl>=3.1.0",
        "pandas>=2.0.0",
        "lxml>=4.9.0",
    ],
    entry_points={
        "console_scripts": [
            "hh-scraper=main_pro:main",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: Other/Proprietary License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
)