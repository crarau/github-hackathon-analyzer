#!/usr/bin/env python3
"""
Local Solace Demo - Simulates Solace messaging locally for testing
Run this to see the event-driven architecture in action!
"""

import asyncio
import json
import random
import time
from datetime import datetime
from typing import Dict, List, Any
from collections import defaultdict
from threading import Thread, Lock
import queue

from github_fetcher import GitHubFetcher
from models import Repository
from recommender import HackathonRecommender


class LocalEventBus:
    """Simulates Solace PubSub+ locally"""
    
    def __init__(self):
        self.subscribers = defaultdict(list)
        self.message_queue = queue.Queue()
        self.running = True
        
        # Start message dispatcher
        Thread(target=self._dispatcher, daemon=True).start()
    
    def subscribe(self, topic_pattern: str, callback):
        """Subscribe to a topic pattern"""
        self.subscribers[topic_pattern].append(callback)
        print(f"📡 Subscribed to: {topic_pattern}")
    
    def publish(self, topic: str, message: Dict):
        """Publish message to topic"""
        self.message_queue.put((topic, message))
    
    def _dispatcher(self):
        """Dispatch messages to subscribers"""
        while self.running:
            try:
                topic, message = self.message_queue.get(timeout=1)
                
                # Find matching subscribers
                for pattern, callbacks in self.subscribers.items():
                    if self._matches_pattern(topic, pattern):
                        for callback in callbacks:
                            Thread(target=callback, args=(topic, message), daemon=True).start()
            except:
                pass
    
    def _matches_pattern(self, topic: str, pattern: str) -> bool:
        """Check if topic matches pattern (supports + wildcard)"""
        pattern_parts = pattern.split("/")
        topic_parts = topic.split("/")
        
        if len(pattern_parts) != len(topic_parts):
            return False
        
        for p, t in zip(pattern_parts, topic_parts):
            if p != "+" and p != t:
                return False
        
        return True


class LocalAgent:
    """Simulated agent that processes via event bus"""
    
    def __init__(self, agent_type: str, agent_id: str, event_bus: LocalEventBus):
        self.agent_type = agent_type
        self.agent_id = agent_id
        self.event_bus = event_bus
        
        # Subscribe to tasks
        event_bus.subscribe("hackathon/tasks/analyze", self.process_task)
        print(f"🤖 {agent_id} started")
    
    def process_task(self, topic: str, message: Dict):
        """Process incoming task"""
        repo = message.get("repository", {})
        
        # Simulate processing time
        time.sleep(random.uniform(0.1, 0.5))
        
        # Generate result based on agent type
        if self.agent_type == "ai_detector":
            result = self._analyze_ai(repo)
        elif self.agent_type == "complexity_analyzer":
            result = self._analyze_complexity(repo)
        elif self.agent_type == "hackathon_evaluator":
            result = self._evaluate_hackathon(repo)
        else:
            result = {}
        
        # Publish result
        result_topic = f"hackathon/results/{self.agent_type}/{repo.get('name', 'unknown')}"
        self.event_bus.publish(result_topic, result)
        print(f"   {self.agent_id}: Processed {repo.get('name')}")
    
    def _analyze_ai(self, repo: Dict) -> Dict:
        """AI detection logic"""
        ai_keywords = ["ai", "ml", "llm", "gpt", "neural", "machine learning"]
        text = f"{repo.get('description', '')} {' '.join(repo.get('topics', []))}".lower()
        
        score = sum(10 for kw in ai_keywords if kw in text)
        
        return {
            "agent_type": self.agent_type,
            "agent_id": self.agent_id,
            "repo_name": repo.get("name"),
            "ai_score": min(score, 100),
            "timestamp": datetime.now().isoformat()
        }
    
    def _analyze_complexity(self, repo: Dict) -> Dict:
        """Complexity analysis logic"""
        language_scores = {
            "Rust": 90, "C++": 85, "Go": 70,
            "TypeScript": 60, "Python": 50, "JavaScript": 45
        }
        
        score = language_scores.get(repo.get("language", ""), 30)
        
        return {
            "agent_type": self.agent_type,
            "agent_id": self.agent_id,
            "repo_name": repo.get("name"),
            "complexity_score": score,
            "timestamp": datetime.now().isoformat()
        }
    
    def _evaluate_hackathon(self, repo: Dict) -> Dict:
        """Hackathon suitability logic"""
        score = 0
        
        # Language bonus
        if repo.get("language") in ["Python", "JavaScript", "TypeScript"]:
            score += 30
        
        # Star range bonus
        stars = repo.get("stars", 0)
        if 100 < stars < 5000:
            score += 40
        
        # AI topic bonus
        if any("ai" in str(t).lower() for t in repo.get("topics", [])):
            score += 30
        
        return {
            "agent_type": self.agent_type,
            "agent_id": self.agent_id,
            "repo_name": repo.get("name"),
            "hackathon_score": min(score, 100),
            "timestamp": datetime.now().isoformat()
        }


class LocalOrchestrator:
    """Orchestrator using local event bus"""
    
    def __init__(self, event_bus: LocalEventBus):
        self.event_bus = event_bus
        self.results = defaultdict(dict)
        self.results_lock = Lock()
        
        # Subscribe to results
        event_bus.subscribe("hackathon/results/+/+", self.collect_result)
        
        print("🎯 Orchestrator started")
    
    def collect_result(self, topic: str, message: Dict):
        """Collect agent results"""
        repo_name = message.get("repo_name")
        agent_type = message.get("agent_type")
        
        with self.results_lock:
            if repo_name not in self.results:
                self.results[repo_name] = {}
            self.results[repo_name][agent_type] = message
    
    def publish_task(self, repo: Repository):
        """Publish analysis task"""
        task = {
            "repository": {
                "name": repo.name,
                "description": repo.description or "",
                "stars": repo.stars,
                "language": repo.language or "Unknown",
                "topics": repo.topics,
                "url": repo.url
            },
            "timestamp": datetime.now().isoformat()
        }
        
        self.event_bus.publish("hackathon/tasks/analyze", task)
        print(f"📤 Published task: {repo.name}")
    
    def wait_for_results(self, repos: List[Repository], timeout: int = 10):
        """Wait for all results"""
        expected_agents = {"ai_detector", "complexity_analyzer", "hackathon_evaluator"}
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            complete = True
            for repo in repos:
                agents_responded = set(self.results.get(repo.name, {}).keys())
                if not agents_responded >= expected_agents:
                    complete = False
                    break
            
            if complete:
                print("✅ All agents completed!")
                break
            
            time.sleep(0.5)
    
    def aggregate_scores(self, repos: List[Repository]) -> List[Repository]:
        """Aggregate results into repo objects"""
        for repo in repos:
            repo_results = self.results.get(repo.name, {})
            
            # Extract scores
            repo.ai_score = repo_results.get("ai_detector", {}).get("ai_score", 0)
            repo.complexity_score = repo_results.get("complexity_analyzer", {}).get("complexity_score", 50)
            repo.hackathon_score = repo_results.get("hackathon_evaluator", {}).get("hackathon_score", 0)
            
            repo.analysis_notes = repo_results
        
        return repos


def run_demo():
    """Run the complete Solace-style demo locally"""
    
    print("""
    ╔════════════════════════════════════════════════════════╗
    ║   GITHUB HACKATHON ANALYZER - SOLACE ARCHITECTURE     ║
    ║   Event-Driven Multi-Agent System Demo                ║
    ╚════════════════════════════════════════════════════════╝
    """)
    
    # Create event bus (simulates Solace)
    print("🚌 Starting local event bus (simulates Solace PubSub+)...")
    event_bus = LocalEventBus()
    
    # Start agents (these would be separate microservices)
    print("\n🤖 Starting agent swarm...")
    agents = []
    
    # Start 2 instances of each agent type (demonstrates scaling)
    for i in range(2):
        agents.append(LocalAgent("ai_detector", f"ai_detector_{i+1}", event_bus))
        agents.append(LocalAgent("complexity_analyzer", f"complexity_{i+1}", event_bus))
        agents.append(LocalAgent("hackathon_evaluator", f"hackathon_{i+1}", event_bus))
    
    print(f"   Started {len(agents)} agents (2 instances per type)")
    
    # Start orchestrator
    print("\n🎯 Starting orchestrator...")
    orchestrator = LocalOrchestrator(event_bus)
    
    # Fetch repositories
    print("\n📊 Fetching GitHub repositories...")
    fetcher = GitHubFetcher()
    repos = fetcher.fetch_trending_repos(days=30, limit=10)
    
    if not repos:
        # Use mock data for demo
        repos = [
            Repository(
                name="test-ai-project",
                full_name="demo/test-ai-project",
                description="AI-powered tool using GPT",
                stars=1500,
                url="https://github.com/demo/test",
                language="Python",
                topics=["ai", "gpt", "tool"]
            ),
            Repository(
                name="web-dashboard",
                full_name="demo/web-dashboard",
                description="Modern dashboard application",
                stars=500,
                url="https://github.com/demo/dash",
                language="TypeScript",
                topics=["dashboard", "webapp"]
            )
        ]
        print("   Using mock data for demo")
    
    print(f"✅ Got {len(repos)} repositories")
    
    # Publish all tasks
    print("\n🚀 Publishing tasks to event bus...")
    for repo in repos:
        orchestrator.publish_task(repo)
        time.sleep(0.1)
    
    # Wait for results
    print("\n⏳ Waiting for agents to process (via event-driven messaging)...")
    orchestrator.wait_for_results(repos, timeout=15)
    
    # Aggregate and rank
    print("\n📊 Aggregating results...")
    analyzed = orchestrator.aggregate_scores(repos)
    
    # Generate recommendations
    recommender = HackathonRecommender()
    recommendations = recommender.get_recommendations(analyzed, top_n=5)
    
    # Display results
    print("\n" + "=" * 70)
    print("🏆 TOP REPOSITORIES (Analyzed via Event-Driven Architecture)")
    print("=" * 70)
    
    for i, repo in enumerate(recommendations["top_overall"][:5], 1):
        print(f"""
{i}. {repo.name} ⭐ {repo.stars:,}
   Language: {repo.language}
   Scores: Hackathon={repo.hackathon_score}, AI={repo.ai_score}, Complexity={repo.complexity_score}
   URL: {repo.url}
        """)
    
    # Show agent participation
    print("\n" + "=" * 70)
    print("🤖 AGENT PARTICIPATION (Event-Driven)")
    print("=" * 70)
    
    agent_counts = defaultdict(int)
    for repo_name, results in orchestrator.results.items():
        for agent_type, result in results.items():
            if isinstance(result, dict):
                agent_id = result.get("agent_id", agent_type)
                agent_counts[agent_id] += 1
    
    for agent_id, count in sorted(agent_counts.items()):
        print(f"• {agent_id}: Processed {count} repos")
    
    print("""
    ✅ Demo Complete!
    
    This demonstrates:
    • Event-driven architecture (pub/sub messaging)
    • Multiple agent instances processing in parallel
    • Loose coupling between services
    • Scalable architecture ready for Solace PubSub+
    
    To run with real Solace:
    1. Start Solace: docker run -p 8080:8080 -p 1883:1883 solace/solace-pubsub-standard
    2. Run agents as separate services
    3. Scale dynamically: docker-compose up --scale ai-detector=10
    """)


if __name__ == "__main__":
    run_demo()