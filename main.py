#!/usr/bin/env python3
"""
GitHub Hackathon Analyzer - Main entry point
Analyzes trending GitHub repositories using AI swarm to find the best hackathon projects
"""

import os
import sys
import json
import asyncio
from datetime import datetime
from dotenv import load_dotenv

from github_fetcher import GitHubFetcher
from orchestrator import SwarmOrchestrator
from recommender import HackathonRecommender

# Load environment variables
load_dotenv()


def print_header():
    """Print application header"""
    print("=" * 80)
    print("🚀 GITHUB HACKATHON ANALYZER")
    print("=" * 80)
    print("\nAnalyzing trending repositories for hackathon potential...\n")


def print_results(recommendations, analyzed_repos):
    """Display analysis results"""
    
    print("\n" + "=" * 80)
    print("📊 ANALYSIS COMPLETE")
    print("=" * 80)
    
    # Top recommendations
    print("\n🏆 TOP 10 HACKATHON RECOMMENDATIONS:")
    print("-" * 40)
    
    for i, repo in enumerate(recommendations["top_overall"], 1):
        print(f"\n{i}. {repo.name} ⭐ {repo.stars:,}")
        print(f"   Language: {repo.language}")
        print(f"   Scores: Hackathon={repo.hackathon_score:.0f}, AI={repo.ai_score:.0f}, Complexity={repo.complexity_score:.0f}")
        print(f"   Final Score: {repo.analysis_notes.get('final_score', 0):.1f}")
        
        if "hackathon" in repo.analysis_notes:
            reasons = repo.analysis_notes["hackathon"]["suitability_reasons"]
            if reasons:
                print(f"   Why: {', '.join(reasons[:3])}")
        
        if "ai_insight" in repo.analysis_notes:
            insight = repo.analysis_notes['ai_insight'][:150]
            print(f"   AI Says: {insight}...")
        
        print(f"   URL: {repo.url}")
    
    # AI Projects
    print("\n" + "=" * 80)
    print("🤖 BEST AI/ML PROJECTS:")
    print("-" * 40)
    
    ai_projects = recommendations["best_ai_projects"]
    if ai_projects:
        for repo in ai_projects[:3]:
            print(f"• {repo.name} - AI Score: {repo.ai_score:.0f}")
            if "ai" in repo.analysis_notes:
                keywords = repo.analysis_notes["ai"]["ai_keywords"]
                print(f"  Keywords: {', '.join(keywords[:5])}")
                print(f"  URL: {repo.url}")
    else:
        print("  No strong AI/ML projects found in this batch")
    
    # Easy to implement
    print("\n" + "=" * 80)
    print("⚡ EASIEST TO IMPLEMENT:")
    print("-" * 40)
    
    for repo in recommendations["easiest_to_implement"][:3]:
        print(f"• {repo.name} - Complexity: {repo.complexity_score:.0f} ({repo.language})")
        print(f"  URL: {repo.url}")
    
    # Hidden gems
    print("\n" + "=" * 80)
    print("💎 HIDDEN GEMS (Low stars, high potential):")
    print("-" * 40)
    
    hidden = recommendations["hidden_gems"]
    if hidden:
        for repo in hidden[:3]:
            print(f"• {repo.name} - {repo.stars:,} stars, Score: {repo.hackathon_score:.0f}")
            print(f"  URL: {repo.url}")
    else:
        print("  No hidden gems found (all repos either have high stars or low scores)")
    
    # Summary stats
    print("\n" + "=" * 80)
    print("📈 ANALYSIS STATISTICS:")
    print("-" * 40)
    print(f"• Total repositories analyzed: {len(analyzed_repos)}")
    print(f"• Average hackathon score: {sum(r.hackathon_score for r in analyzed_repos) / len(analyzed_repos):.1f}")
    print(f"• AI projects found: {len([r for r in analyzed_repos if r.ai_score > 50])}")
    print(f"• High complexity projects: {len([r for r in analyzed_repos if r.complexity_score > 70])}")


def save_results(recommendations, analyzed_repos, filename="analysis_results.json"):
    """Save results to JSON file"""
    
    output = {
        "timestamp": datetime.now().isoformat(),
        "total_analyzed": len(analyzed_repos),
        "recommendations": {}
    }
    
    # Save top repos from each category
    for category, repos in recommendations.items():
        output["recommendations"][category] = [
            {
                "name": r.name,
                "url": r.url,
                "stars": r.stars,
                "language": r.language,
                "description": r.description[:200] if r.description else "",
                "scores": {
                    "hackathon": r.hackathon_score,
                    "ai": r.ai_score,
                    "complexity": r.complexity_score,
                    "final": r.analysis_notes.get("final_score", 0)
                },
                "topics": r.topics[:5]  # Limit topics to save space
            }
            for r in repos[:10]  # Save top 10 from each category
        ]
    
    filepath = os.path.join(os.path.dirname(__file__), filename)
    with open(filepath, "w") as f:
        json.dump(output, f, indent=2)
    
    print(f"\n✅ Results saved to: {filepath}")


async def main():
    """Main execution function"""
    
    print_header()
    
    # Parse command line arguments
    days = 30
    limit = 50
    
    if len(sys.argv) > 1:
        try:
            limit = int(sys.argv[1])
            print(f"📝 Custom limit: {limit} repositories")
        except ValueError:
            print(f"⚠️ Invalid limit '{sys.argv[1]}', using default: {limit}")
    
    if len(sys.argv) > 2:
        try:
            days = int(sys.argv[2])
            print(f"📝 Custom time range: {days} days")
        except ValueError:
            print(f"⚠️ Invalid days '{sys.argv[2]}', using default: {days}")
    
    # Step 1: Fetch repositories
    fetcher = GitHubFetcher()
    fetcher.get_rate_limit_status()
    
    repos = fetcher.fetch_trending_repos(days=days, limit=limit)
    
    if not repos:
        print("\n❌ No repositories to analyze. Exiting.")
        return
    
    # Step 2: Analyze with swarm
    orchestrator = SwarmOrchestrator(use_ai=True)
    analyzed_repos = await orchestrator.analyze_all(repos)
    
    # Step 3: Get recommendations
    recommender = HackathonRecommender()
    recommendations = recommender.get_recommendations(analyzed_repos)
    
    # Step 4: Display and save results
    print_results(recommendations, analyzed_repos)
    save_results(recommendations, analyzed_repos)
    
    # Check rate limits again
    print("\n")
    fetcher.get_rate_limit_status()
    
    print("\n🎯 Ready for your hackathon! Good luck! 🚀")


if __name__ == "__main__":
    # Install python-dotenv if not available
    try:
        import dotenv
    except ImportError:
        print("Installing python-dotenv...")
        os.system("pip install python-dotenv")
        import dotenv
    
    asyncio.run(main())