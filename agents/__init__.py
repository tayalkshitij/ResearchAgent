"""Agents module for the Academic Research System."""

from .base_agent import BaseAgent
from .research_agent import ResearchAgent
from .evaluation_agent import EvaluationAgent
from .writing_agent import WritingAgent
from .code_agent import CodeGenerationAgent

__all__ = [
    "BaseAgent",
    "ResearchAgent",
    "EvaluationAgent",
    "WritingAgent",
    "CodeGenerationAgent",
]
