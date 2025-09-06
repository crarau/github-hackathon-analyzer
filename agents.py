"""
Analysis agents for evaluating GitHub repositories
"""

from typing import Dict, Any
from datetime import datetime, timezone
from models import Repository


class AnalysisAgent:
    """Base class for analysis agents"""
    
    def __init__(self, name: str, capability: str):
        self.name = name
        self.capability = capability
    
    async def analyze(self, repo: Repository) -> Dict[str, Any]:
        """Analyze repository"""
        raise NotImplementedError


class AIDetectorAgent(AnalysisAgent):
    """Detects AI/ML content in repositories"""
    
    def __init__(self):
        super().__init__("AIDetector", "ai_detection")
    
    async def analyze(self, repo: Repository) -> Dict[str, Any]:
        """Detect AI/ML content"""
        ai_keywords = [
            "ai", "ml", "machine learning", "deep learning", "neural", 
            "gpt", "llm", "transformer", "bert", "tensorflow", "pytorch",
            "openai", "anthropic", "langchain", "vector", "embedding",
            "huggingface", "model", "training", "inference", "dataset",
            "nlp", "computer vision", "rag", "agent", "chatbot"
        ]
        
        # Check description and topics
        text = f"{repo.description} {' '.join(repo.topics)} {repo.name}".lower()
        
        score = 0
        found_keywords = []
        for keyword in ai_keywords:
            if keyword in text:
                score += 10
                found_keywords.append(keyword)
        
        # Language bonus for AI projects
        if repo.language in ["Python", "JavaScript", "TypeScript"]:
            score += 5
        
        # Special boost for certain topics
        if any(topic in ["artificial-intelligence", "machine-learning", "deep-learning", "llm"] for topic in repo.topics):
            score += 20
        
        return {
            "ai_score": min(score, 100),
            "ai_keywords": found_keywords,
            "is_ai_project": score > 20
        }


class ComplexityAnalyzerAgent(AnalysisAgent):
    """Analyzes project complexity"""
    
    def __init__(self):
        super().__init__("ComplexityAnalyzer", "complexity_analysis")
    
    async def analyze(self, repo: Repository) -> Dict[str, Any]:
        """Analyze complexity based on various factors"""
        score = 0
        factors = []
        
        # Language complexity scoring
        language_complexity = {
            "Rust": 90, "C++": 85, "C": 80, "Go": 70,
            "Java": 65, "TypeScript": 60, "Python": 50,
            "JavaScript": 45, "Ruby": 40, "Shell": 20,
            "HTML": 10, "CSS": 10, "Markdown": 5
        }
        
        lang_score = language_complexity.get(repo.language, 30)
        score += lang_score
        factors.append(f"Language ({repo.language}): {lang_score}")
        
        # Topics complexity
        complex_topics = [
            "distributed", "blockchain", "quantum", "compiler", 
            "kernel", "cryptography", "operating-system", "database",
            "networking", "embedded", "real-time", "concurrency"
        ]
        
        for topic in repo.topics:
            if any(ct in topic.lower() for ct in complex_topics):
                score += 15
                factors.append(f"Complex topic: {topic}")
        
        # Description length as proxy for complexity
        if repo.description and len(repo.description) > 100:
            score += 10
            factors.append("Detailed description")
        
        # Star count can indicate complexity (very popular = likely complex)
        if repo.stars > 10000:
            score += 10
            factors.append("High popularity (likely complex)")
        
        return {
            "complexity_score": min(score, 100),
            "complexity_factors": factors,
            "complexity_level": "High" if score > 70 else "Medium" if score > 40 else "Low"
        }


class HackathonSuitabilityAgent(AnalysisAgent):
    """Evaluates hackathon suitability"""
    
    def __init__(self):
        super().__init__("HackathonEvaluator", "hackathon_suitability")
    
    async def analyze(self, repo: Repository) -> Dict[str, Any]:
        """Evaluate if suitable for hackathon"""
        score = 0
        reasons = []
        
        # Recent activity (good for hackathons)
        if repo.pushed_at:
            try:
                pushed_date = datetime.fromisoformat(repo.pushed_at.replace("Z", "+00:00"))
                days_old = (datetime.now(timezone.utc) - pushed_date).days
                if days_old < 30:
                    score += 30
                    reasons.append("Recently active")
                elif days_old < 90:
                    score += 15
                    reasons.append("Active in last 3 months")
            except:
                pass
        
        # Moderate complexity is best for hackathons
        if repo.language in ["Python", "JavaScript", "TypeScript", "Go"]:
            score += 20
            reasons.append(f"Hackathon-friendly language: {repo.language}")
        
        # Good topics for hackathons
        hackathon_topics = [
            "api", "webapp", "tool", "cli", "bot", "automation", 
            "dashboard", "app", "extension", "plugin", "integration",
            "prototype", "mvp", "demo", "starter", "template"
        ]
        
        for topic in repo.topics:
            if any(ht in topic.lower() for ht in hackathon_topics):
                score += 10
                reasons.append(f"Hackathon topic: {topic}")
                break  # Only count once
        
        # Star count (sweet spot for hackathons)
        if 100 < repo.stars < 5000:
            score += 25
            reasons.append("Perfect popularity range for hackathon")
        elif repo.stars <= 100:
            score += 20
            reasons.append("New project - room for innovation")
        elif 5000 <= repo.stars < 50000:
            score += 15
            reasons.append("Popular but manageable")
        
        # AI projects are hot for hackathons
        if any("ai" in t.lower() or "llm" in t.lower() or "ml" in t.lower() for t in repo.topics):
            score += 20
            reasons.append("AI/ML project - trending topic")
        
        # Bonus for certain combinations
        if repo.language == "Python" and any("ai" in t.lower() for t in repo.topics):
            score += 10
            reasons.append("Python + AI combo")
        
        return {
            "hackathon_score": min(score, 100),
            "suitability_reasons": reasons,
            "recommendation": "Excellent" if score > 70 else "Good" if score > 50 else "Consider" if score > 30 else "Skip"
        }