#!/usr/bin/env python3
"""
Solace Agent Service - Runs as independent microservice
Each agent subscribes to the event mesh and processes tasks
"""

import os
import sys
import json
import time
import random
import paho.mqtt.client as mqtt
from datetime import datetime
from typing import Dict, Any

# Agent type from environment variable
AGENT_TYPE = os.getenv("AGENT_TYPE", "ai_detector")
AGENT_ID = f"{AGENT_TYPE}_{random.randint(1000, 9999)}"

# Solace connection settings
SOLACE_HOST = os.getenv("SOLACE_HOST", "localhost")
SOLACE_PORT = 1883  # MQTT port
SOLACE_USERNAME = os.getenv("SOLACE_USERNAME", "admin")
SOLACE_PASSWORD = os.getenv("SOLACE_PASSWORD", "admin")

# Topics
TASK_TOPIC = "hackathon/tasks/analyze"
RESULT_TOPIC = f"hackathon/results/{AGENT_TYPE}"


class SolaceAgent:
    """Base agent that connects to Solace via MQTT"""
    
    def __init__(self):
        self.client = mqtt.Client(client_id=AGENT_ID, clean_session=True)
        self.client.username_pw_set(SOLACE_USERNAME, SOLACE_PASSWORD)
        
        # Set callbacks
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        self.client.on_disconnect = self.on_disconnect
        
        print(f"🤖 {AGENT_ID} initialized")
    
    def on_connect(self, client, userdata, flags, rc):
        """Callback when connected to Solace"""
        if rc == 0:
            print(f"✅ {AGENT_ID} connected to Solace")
            # Subscribe to task topic
            client.subscribe(TASK_TOPIC)
            print(f"📡 Subscribed to {TASK_TOPIC}")
        else:
            print(f"❌ Connection failed with code {rc}")
    
    def on_disconnect(self, client, userdata, rc):
        """Callback when disconnected"""
        print(f"🔌 {AGENT_ID} disconnected from Solace")
        if rc != 0:
            print("Unexpected disconnection, will reconnect...")
    
    def on_message(self, client, userdata, msg):
        """Process incoming task message"""
        try:
            task = json.loads(msg.payload.decode())
            print(f"📥 {AGENT_ID} received task for: {task.get('repo_name', 'unknown')}")
            
            # Process based on agent type
            result = self.process_task(task)
            
            # Publish result
            self.publish_result(result)
            
        except Exception as e:
            print(f"❌ Error processing message: {e}")
    
    def process_task(self, task: Dict) -> Dict:
        """Process task based on agent type"""
        repo = task.get("repository", {})
        
        if AGENT_TYPE == "ai_detector":
            return self.analyze_ai_content(repo)
        elif AGENT_TYPE == "complexity_analyzer":
            return self.analyze_complexity(repo)
        elif AGENT_TYPE == "hackathon_evaluator":
            return self.evaluate_hackathon_suitability(repo)
        else:
            return {"error": f"Unknown agent type: {AGENT_TYPE}"}
    
    def analyze_ai_content(self, repo: Dict) -> Dict:
        """AI Detection Logic"""
        ai_keywords = [
            "ai", "ml", "machine learning", "deep learning", "neural",
            "gpt", "llm", "transformer", "bert", "tensorflow", "pytorch",
            "openai", "anthropic", "langchain", "vector", "embedding"
        ]
        
        text = f"{repo.get('description', '')} {' '.join(repo.get('topics', []))} {repo.get('name', '')}".lower()
        
        score = 0
        found_keywords = []
        for keyword in ai_keywords:
            if keyword in text:
                score += 10
                found_keywords.append(keyword)
        
        # Language bonus
        if repo.get("language") in ["Python", "JavaScript", "TypeScript"]:
            score += 5
        
        return {
            "agent_id": AGENT_ID,
            "agent_type": AGENT_TYPE,
            "repo_name": repo.get("name"),
            "ai_score": min(score, 100),
            "ai_keywords": found_keywords[:5],
            "is_ai_project": score > 20,
            "timestamp": datetime.now().isoformat()
        }
    
    def analyze_complexity(self, repo: Dict) -> Dict:
        """Complexity Analysis Logic"""
        language_complexity = {
            "Rust": 90, "C++": 85, "C": 80, "Go": 70,
            "Java": 65, "TypeScript": 60, "Python": 50,
            "JavaScript": 45, "Ruby": 40, "Shell": 20
        }
        
        score = language_complexity.get(repo.get("language", "Unknown"), 30)
        factors = [f"Language: {repo.get('language')}"]
        
        # Complex topics
        complex_topics = ["distributed", "blockchain", "quantum", "compiler", "kernel"]
        for topic in repo.get("topics", []):
            if any(ct in topic.lower() for ct in complex_topics):
                score += 15
                factors.append(f"Complex topic: {topic}")
        
        return {
            "agent_id": AGENT_ID,
            "agent_type": AGENT_TYPE,
            "repo_name": repo.get("name"),
            "complexity_score": min(score, 100),
            "complexity_factors": factors[:3],
            "complexity_level": "High" if score > 70 else "Medium" if score > 40 else "Low",
            "timestamp": datetime.now().isoformat()
        }
    
    def evaluate_hackathon_suitability(self, repo: Dict) -> Dict:
        """Hackathon Suitability Logic"""
        score = 0
        reasons = []
        
        # Language suitability
        if repo.get("language") in ["Python", "JavaScript", "TypeScript", "Go"]:
            score += 20
            reasons.append(f"Hackathon-friendly: {repo.get('language')}")
        
        # Star count
        stars = repo.get("stars", 0)
        if 100 < stars < 5000:
            score += 25
            reasons.append("Good popularity range")
        elif stars <= 100:
            score += 20
            reasons.append("New project opportunity")
        
        # AI/ML bonus
        topics = repo.get("topics", [])
        if any("ai" in t.lower() or "ml" in t.lower() for t in topics):
            score += 30
            reasons.append("AI/ML trending topic")
        
        # Hackathon topics
        hackathon_keywords = ["tool", "cli", "api", "dashboard", "app"]
        for keyword in hackathon_keywords:
            if keyword in str(topics).lower():
                score += 10
                reasons.append(f"Hackathon keyword: {keyword}")
                break
        
        return {
            "agent_id": AGENT_ID,
            "agent_type": AGENT_TYPE,
            "repo_name": repo.get("name"),
            "hackathon_score": min(score, 100),
            "suitability_reasons": reasons[:3],
            "recommendation": "Excellent" if score > 70 else "Good" if score > 50 else "Consider",
            "timestamp": datetime.now().isoformat()
        }
    
    def publish_result(self, result: Dict):
        """Publish result back to Solace"""
        topic = f"{RESULT_TOPIC}/{result.get('repo_name', 'unknown')}"
        payload = json.dumps(result)
        
        self.client.publish(topic, payload, qos=1)
        print(f"📤 {AGENT_ID} published result to {topic}")
    
    def start(self):
        """Connect and start processing"""
        print(f"🚀 Starting {AGENT_ID}...")
        print(f"📡 Connecting to Solace at {SOLACE_HOST}:{SOLACE_PORT}")
        
        # Connect to Solace
        try:
            self.client.connect(SOLACE_HOST, SOLACE_PORT, 60)
            
            # Start processing loop
            self.client.loop_forever()
            
        except Exception as e:
            print(f"❌ Failed to connect: {e}")
            sys.exit(1)


if __name__ == "__main__":
    print(f"""
    ╔══════════════════════════════════════╗
    ║   SOLACE AGENT SERVICE               ║
    ║   Type: {AGENT_TYPE:28} ║
    ║   ID: {AGENT_ID:30} ║
    ╚══════════════════════════════════════╝
    """)
    
    agent = SolaceAgent()
    agent.start()