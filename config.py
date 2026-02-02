"""Configuration settings for the Academic Research Paper Generation System."""

import os
from dotenv import load_dotenv

load_dotenv()

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")

# Semantic Scholar Configuration
SEMANTIC_SCHOLAR_API_KEY = os.getenv("SEMANTIC_SCHOLAR_API_KEY")  # Optional
SEMANTIC_SCHOLAR_BASE_URL = "https://api.semanticscholar.org/graph/v1"

# arXiv Configuration
ARXIV_BASE_URL = "https://export.arxiv.org/api/query"

# Web Search Configuration (optional)
SERPER_API_KEY = os.getenv("SERPER_API_KEY")  # For web search
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")  # Alternative: Google Custom Search
GOOGLE_SEARCH_CX = os.getenv("GOOGLE_SEARCH_CX")

# Search Configuration
DEFAULT_PAPER_LIMIT = 20  # Papers to fetch per source
MAX_REFINEMENT_ITERATIONS = 2

# Paper Generation Settings
GENERATE_CODE_BY_DEFAULT = True
USE_WEB_SEARCH_BY_DEFAULT = True

# Output Settings
OUTPUT_FORMATS = ["markdown", "latex", "json", "bibtex"]

# Validate required configuration
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY environment variable is required")
