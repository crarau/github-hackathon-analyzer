"""
Data models for GitHub repositories
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any


@dataclass
class Repository:
    """GitHub repository data model"""
    name: str
    full_name: str
    description: str
    stars: int
    url: str
    language: str
    topics: List[str] = field(default_factory=list)
    readme_content: str = ""
    created_at: str = ""
    pushed_at: str = ""
    
    # Analysis results
    ai_score: float = 0.0
    complexity_score: float = 0.0
    hackathon_score: float = 0.0
    analysis_notes: Dict[str, Any] = field(default_factory=dict)