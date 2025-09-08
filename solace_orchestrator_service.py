#!/usr/bin/env python3
"""
Solace Orchestrator Service - Publishes tasks and collects results
"""

import os
import json
import time
import asyncio
import paho.mqtt.client as mqtt
from datetime import datetime
from typing import Dict, List, Any
from collections import defaultdict
from threading import Lock

from github_fetcher import GitHubFetcher
from models import Repository
from recommender import HackathonRecommender

# Solace connection settings
SOLACE_HOST = os.getenv("SOLACE_HOST", "localhost")
SOLACE_PORT = 1883  # MQTT port
SOLACE_USERNAME = os.getenv("SOLACE_USERNAME", "admin")
SOLACE_PASSWORD = os.getenv("SOLACE_PASSWORD", "admin")

# Topics
TASK_TOPIC = "hackathon/tasks/analyze"
RESULT_TOPIC = "hackathon/results/+"  # Subscribe to all agent results


class SolaceOrchestrator:
    """Orchestrator that publishes tasks via Solace"""
    
    def __init__(self):
        self.client = mqtt.Client(client_id="orchestrator_main", clean_session=True)
        self.client.username_pw_set(SOLACE_USERNAME, SOLACE_PASSWORD)
        
        # Set callbacks
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        
        # Track results
        self.results = defaultdict(dict)
        self.results_lock = Lock()
        self.pending_repos = set()
        
        # Expected agent types
        self.expected_agents = {"ai_detector", "complexity_analyzer", "hackathon_evaluator"}
        
        print("🎯 Orchestrator initialized")
    
    def on_connect(self, client, userdata, flags, rc):
        """Callback when connected to Solace"""
        if rc == 0:
            print("✅ Orchestrator connected to Solace")
            # Subscribe to all result topics
            client.subscribe("hackathon/results/+/+")
            print(f"📡 Subscribed to result topics")
        else:
            print(f"❌ Connection failed with code {rc}")
    
    def on_message(self, client, userdata, msg):
        """Process agent results"""
        try:
            result = json.loads(msg.payload.decode())
            repo_name = result.get("repo_name")
            agent_type = result.get("agent_type")
            
            if repo_name and agent_type:
                with self.results_lock:
                    if repo_name not in self.results:
                        self.results[repo_name] = {}
                    
                    self.results[repo_name][agent_type] = result
                    
                    # Check if all agents have responded
                    if set(self.results[repo_name].keys()) >= self.expected_agents:
                        print(f"✅ All agents completed for: {repo_name}")
                        if repo_name in self.pending_repos:
                            self.pending_repos.remove(repo_name)
                    
                print(f"📥 Received {agent_type} result for {repo_name}")
                
        except Exception as e:
            print(f"❌ Error processing result: {e}")
    
    def publish_task(self, repo: Repository):
        """Publish repository analysis task"""
        task = {
            "task_id": f"{repo.name}_{int(time.time())}",
            "repository": {
                "name": repo.name,
                "full_name": repo.full_name,
                "description": repo.description or "",
                "stars": repo.stars,
                "language": repo.language or "Unknown",
                "topics": repo.topics,
                "url": repo.url
            },
            "timestamp": datetime.now().isoformat()
        }
        
        payload = json.dumps(task)
        self.client.publish(TASK_TOPIC, payload, qos=1)
        
        self.pending_repos.add(repo.name)
        print(f"📤 Published task for: {repo.name}")
    
    def wait_for_results(self, repos: List[Repository], timeout: int = 30) -> Dict:
        """Wait for all agents to process all repos"""
        start_time = time.time()
        
        while self.pending_repos and (time.time() - start_time) < timeout:
            time.sleep(0.5)
            remaining = len(self.pending_repos)
            if remaining > 0 and int(time.time()) % 5 == 0:
                print(f"⏳ Waiting for {remaining} repos to complete...")
        
        if self.pending_repos:
            print(f"⚠️ Timeout! {len(self.pending_repos)} repos incomplete")
        
        return dict(self.results)
    
    def aggregate_scores(self, repos: List[Repository]) -> List[Repository]:
        """Aggregate agent results into final scores"""
        for repo in repos:
            repo_results = self.results.get(repo.name, {})
            
            # AI Score
            ai_result = repo_results.get("ai_detector", {})
            repo.ai_score = ai_result.get("ai_score", 0)
            
            # Complexity Score
            complexity_result = repo_results.get("complexity_analyzer", {})
            repo.complexity_score = complexity_result.get("complexity_score", 50)
            
            # Hackathon Score
            hackathon_result = repo_results.get("hackathon_evaluator", {})
            repo.hackathon_score = hackathon_result.get("hackathon_score", 0)
            
            # Store all analysis notes
            repo.analysis_notes = {
                "ai": ai_result,
                "complexity": complexity_result,
                "hackathon": hackathon_result
            }
        
        return repos
    
    def run_analysis(self, limit: int = 20):
        """Main analysis workflow"""
        print("""
        ╔══════════════════════════════════════════════╗
        ║   SOLACE ORCHESTRATOR SERVICE                ║
        ║   Event-Driven GitHub Repository Analysis    ║
        ╚══════════════════════════════════════════════╝
        """)
        
        # Connect to Solace
        print(f"🔌 Connecting to Solace at {SOLACE_HOST}:{SOLACE_PORT}")
        self.client.connect(SOLACE_HOST, SOLACE_PORT, 60)
        
        # Start MQTT loop in background
        self.client.loop_start()
        
        # Wait for connection
        time.sleep(2)
        
        # Fetch repositories
        print(f"\n📊 Fetching top {limit} repositories...")
        fetcher = GitHubFetcher()
        repos = fetcher.fetch_trending_repos(days=30, limit=limit)
        
        if not repos:
            print("❌ No repositories found")
            return
        
        print(f"✅ Found {len(repos)} repositories")
        
        # Publish all tasks
        print("\n🚀 Publishing tasks to agent swarm...")
        for repo in repos:
            self.publish_task(repo)
            time.sleep(0.1)  # Small delay to avoid overwhelming
        
        # Wait for results
        print(f"\n⏳ Waiting for {len(self.expected_agents)} agent types to process {len(repos)} repos...")
        results = self.wait_for_results(repos, timeout=60)
        
        # Aggregate scores
        print("\n📊 Aggregating results...")
        analyzed_repos = self.aggregate_scores(repos)
        
        # Generate recommendations
        recommender = HackathonRecommender()
        recommendations = recommender.get_recommendations(analyzed_repos, top_n=10)
        
        # Display results
        print("\n" + "=" * 60)
        print("🏆 TOP 10 HACKATHON RECOMMENDATIONS (via Solace)")
        print("=" * 60)
        
        for i, repo in enumerate(recommendations["top_overall"], 1):
            final_score = repo.analysis_notes.get("final_score", 0)
            print(f"""
{i}. {repo.name} ⭐ {repo.stars:,}
   Language: {repo.language}
   Scores: H={repo.hackathon_score}, AI={repo.ai_score}, C={repo.complexity_score}
   URL: {repo.url}
            """)
        
        # Show agent participation
        print("\n" + "=" * 60)
        print("🤖 AGENT PARTICIPATION")
        print("=" * 60)
        
        agent_stats = defaultdict(int)
        for repo_name, agents in results.items():
            for agent_type in agents.keys():
                agent_stats[agent_type] += 1
        
        for agent_type, count in agent_stats.items():
            print(f"• {agent_type}: Processed {count} repos")
        
        print("\n✅ Analysis complete via Solace PubSub+ event mesh!")
        
        # Cleanup
        self.client.loop_stop()
        self.client.disconnect()


if __name__ == "__main__":
    orchestrator = SolaceOrchestrator()
    orchestrator.run_analysis(limit=20)