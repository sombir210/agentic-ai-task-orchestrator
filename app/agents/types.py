"""Common dataclasses shared by all agents."""
from dataclasses import dataclass, field
from typing import List, Dict, Any


@dataclass
class Subtask:
    id: int
    description: str


@dataclass
class RetrievedInfo:
    subtask: Subtask
    query: str
    results: List[Dict[str, str]] = field(default_factory=list)


@dataclass
class AnalyzedInfo:
    subtask: Subtask
    analysis: str
    sources: List[Dict[str, str]] = field(default_factory=list)
