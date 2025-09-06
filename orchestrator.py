"""
Swarm orchestrator for coordinating analysis agents
"""

import os
import asyncio
from typing import List
from dotenv import load_dotenv
import anthropic
from models import Repository
from agents import AIDetectorAgent, ComplexityAnalyzerAgent, HackathonSuitabilityAgent

# Load environment variables
load_dotenv()


class SwarmOrchestrator:
    """Orchestrates the analysis swarm"""
    
    def __init__(self, use_ai: bool = True):
        self.agents = [
            AIDetectorAgent(),
            ComplexityAnalyzerAgent(),
            HackathonSuitabilityAgent()
        ]
        self.use_ai = use_ai
        self.ai_client = None
        
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if use_ai and api_key:
            self.ai_client = anthropic.Anthropic(api_key=api_key)
            print(f"✅ AI-powered analysis enabled (using key ending in ...{api_key[-4:]})")
        elif use_ai:
            print("⚠️ No ANTHROPIC_API_KEY found in .env - AI analysis disabled")
    
    async def analyze_repository(self, repo: Repository) -> Repository:
        """Analyze a single repository with all agents"""
        print(f"  🔍 Analyzing: {repo.name}")
        
        # Run all agents in parallel
        tasks = [agent.analyze(repo) for agent in self.agents]
        results = await asyncio.gather(*tasks)
        
        # Aggregate results
        for result in results:
            if "ai_score" in result:
                repo.ai_score = result["ai_score"]
                repo.analysis_notes["ai"] = result
            elif "complexity_score" in result:
                repo.complexity_score = result["complexity_score"]
                repo.analysis_notes["complexity"] = result
            elif "hackathon_score" in result:
                repo.hackathon_score = result["hackathon_score"]
                repo.analysis_notes["hackathon"] = result
        
        # Optional: Use AI for deeper analysis on high-scoring repos
        if self.ai_client and repo.hackathon_score > 50:
            await self._ai_deep_analysis(repo)
        
        return repo
    
    async def _ai_deep_analysis(self, repo: Repository) -> None:
        """Use AI for deeper analysis of promising repos"""
        try:
            prompt = f"""Analyze this GitHub repository for hackathon potential:
Name: {repo.name}
Description: {repo.description}
Language: {repo.language}
Stars: {repo.stars}
Topics: {', '.join(repo.topics)}

Provide a brief (2-3 sentences) assessment of:
1. Innovation potential
2. Implementation difficulty for 24-hour hackathon
3. Unique selling points

Be concise and practical."""

            response = self.ai_client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=200,
                messages=[{"role": "user", "content": prompt}]
            )
            
            repo.analysis_notes["ai_insight"] = response.content[0].text
            
        except Exception as e:
            print(f"    ⚠️ AI analysis failed: {e}")
    
    async def analyze_all(self, repos: List[Repository]) -> List[Repository]:
        """Analyze all repositories"""
        print(f"\n🐝 Swarm analyzing {len(repos)} repositories...")
        
        analyzed = []
        # Process in batches to avoid overwhelming the system
        batch_size = 5
        
        for i in range(0, len(repos), batch_size):
            batch = repos[i:i+batch_size]
            batch_tasks = [self.analyze_repository(repo) for repo in batch]
            batch_results = await asyncio.gather(*batch_tasks)
            analyzed.extend(batch_results)
            
            # Small delay between batches
            if i + batch_size < len(repos):
                await asyncio.sleep(0.5)
        
        return analyzed