"""Legacy setup.py - this project should fail many checks."""

from setuptools import setup

setup(
    name="badpackage",
    version="0.1.0",
    packages=["mypackage"],
)
