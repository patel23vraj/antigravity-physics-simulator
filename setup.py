from setuptools import setup, find_packages

setup(
    name="antigravity-simulator",
    version="1.0.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
)