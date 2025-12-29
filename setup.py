import os
from setuptools import setup

VERSION = "1.0.0"
if "VERSION" in os.environ:
    VERSION = os.getenv("VERSION")

APP_NAME = "Things Tick"
if "APP_NAME" in os.environ:
    APP_NAME = os.getenv("APP_NAME")

APP = ["main.py"]
DATA_FILES = []
OPTIONS = {
    "argv_emulation": False,
    "iconfile": "icon.icns",
    "plist": {
        "CFBundleName": APP_NAME,
        "CFBundleDisplayName": APP_NAME,
        "CFBundleIdentifier": "com.thingstick.app",
        "CFBundleShortVersionString": VERSION,
        "LSUIElement": True,
    },
    "packages": ["rumps"],
}

setup(
    app=APP,
    name=APP_NAME,
    data_files=DATA_FILES,
    options={"py2app": OPTIONS},
    setup_requires=["py2app"],
)
