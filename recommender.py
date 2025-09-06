"""
Recommendation engine for ranking and categorizing repositories
"""

from typing import List, Dict
from models import Repository


class HackathonRecommender:
    """Recommends best repos for hackathon"""
    
    def rank_repositories(self, repos: List[Repository]) -> List[Repository]:
        """Rank repositories by hackathon suitability"""
        
        # Calculate combined score for each repo
        for repo in repos:
            # Weighted scoring formula
            # Hackathon suitability is most important (50%)
            # AI relevance is trending (30%)
            # Lower complexity is better for hackathons (20%)
            repo.analysis_notes["final_score"] = (
                repo.hackathon_score * 0.5 +
                repo.ai_score * 0.3 +
                (100 - repo.complexity_score) * 0.2
            )
        
        # Sort by final score (highest first)
        ranked = sorted(repos, key=lambda r: r.analysis_notes.get("final_score", 0), reverse=True)
        
        return ranked
    
    def get_recommendations(self, repos: List[Repository], top_n: int = 10) -> Dict[str, List[Repository]]:
        """Get categorized recommendations"""
        
        ranked = self.rank_repositories(repos)
        
        recommendations = {
            "top_overall": ranked[:top_n],
            
            "best_ai_projects": sorted(
                [r for r in repos if r.ai_score > 50], 
                key=lambda r: r.ai_score, 
                reverse=True
            )[:5],
            
            "easiest_to_implement": sorted(
                [r for r in repos if r.complexity_score < 50], 
                key=lambda r: r.complexity_score
            )[:5],
            
            "hidden_gems": [
                r for r in ranked 
                if r.stars < 5000 and r.hackathon_score > 60
            ][:5],
            
            "trending_now": sorted(
                [r for r in repos if r.hackathon_score > 70],
                key=lambda r: r.stars,
                reverse=True
            )[:5]
        }
        
        return recommendations
    
    def get_detailed_report(self, repo: Repository) -> str:
        """Generate detailed report for a single repository"""
        
        report = f"""
Repository: {repo.name}
URL: {repo.url}
Language: {repo.language}
Stars: {repo.stars:,}

Scores:
- Hackathon Suitability: {repo.hackathon_score}/100
- AI/ML Relevance: {repo.ai_score}/100
- Complexity: {repo.complexity_score}/100
- Final Score: {repo.analysis_notes.get('final_score', 0):.1f}/100

Analysis:
"""
        
        if "hackathon" in repo.analysis_notes:
            reasons = repo.analysis_notes["hackathon"]["suitability_reasons"]
            report += f"- Why suitable: {', '.join(reasons)}\n"
            report += f"- Recommendation: {repo.analysis_notes['hackathon']['recommendation']}\n"
        
        if "ai" in repo.analysis_notes and repo.analysis_notes["ai"]["is_ai_project"]:
            keywords = repo.analysis_notes["ai"]["ai_keywords"]
            report += f"- AI Keywords: {', '.join(keywords[:5])}\n"
        
        if "complexity" in repo.analysis_notes:
            level = repo.analysis_notes["complexity"]["complexity_level"]
            report += f"- Complexity Level: {level}\n"
        
        if "ai_insight" in repo.analysis_notes:
            report += f"\nAI Analysis:\n{repo.analysis_notes['ai_insight']}\n"
        
        return report