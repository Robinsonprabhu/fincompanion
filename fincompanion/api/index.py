from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
import sys

# Add the parent directory to sys.path so we can import from backend
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

# Import the actual app from backend.main
from backend.main import app

# Vercel needs the 'app' object to be available at the module level
# We are just re-exporting it here.
