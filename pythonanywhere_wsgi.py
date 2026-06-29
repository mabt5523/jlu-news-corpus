"""
PythonAnywhere WSGI example.

On PythonAnywhere, copy the contents of this file into the WSGI file shown
on the Web tab, then replace YOUR_PYTHONANYWHERE_USERNAME with your username.
"""

import os
import sys

project_home = "/home/YOUR_PYTHONANYWHERE_USERNAME/jlu-news-corpus"
if project_home not in sys.path:
    sys.path.insert(0, project_home)

os.chdir(project_home)

from app import app as application
