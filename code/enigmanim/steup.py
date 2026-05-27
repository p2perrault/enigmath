from setuptools import setup, find_packages

setup(
    name="enigmanim",
    version="0.1.0",
    package_dir={"": "code"},
    packages=find_packages(where="code"),
)