"""Run the local example workflows without an external account."""

import os

os.environ["SUPPLYMIND_DEMO"] = "1"
os.environ["DATABASE_URL"] = ""
os.environ["OPIK_API_KEY"] = ""
from .api.main import app as app
