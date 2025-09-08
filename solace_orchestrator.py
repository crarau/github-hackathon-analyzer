"""
Solace PubSub+ Event-Driven Orchestrator
This shows how to use Solace for true distributed agent orchestration
"""

import os
import json
import asyncio
from typing import Dict, List, Any
from dataclasses import asdict
import solace.messaging.messaging_service as service
from solace.messaging.resources.topic import Topic
from solace.messaging.publisher.persistent_message_publisher import PersistentMessagePublisher
from solace.messaging.receiver.persistent_message_receiver import PersistentMessageReceiver
from models import Repository


class SolaceOrchestrator:
    """
    Event-driven orchestrator using Solace PubSub+ for agent communication
    
    Instead of direct Python calls, this publishes events to topics that agents subscribe to:
    - Publish task to: hackathon/analyze/repo/{repo_name}
    - Agents subscribe to: hackathon/analyze/repo/>
    - Results published to: hackathon/results/{agent_type}/{repo_name}
    """
    
    def __init__(self, solace_config: Dict[str, str] = None):
        """
        Initialize Solace connection
        
        Args:
            solace_config: Dict with host, vpn, username, password
        """
        if not solace_config:
            solace_config = {
                "host": os.getenv("SOLACE_HOST", "localhost:55555"),
                "vpn": os.getenv("SOLACE_VPN", "default"),
                "username": os.getenv("SOLACE_USERNAME", "admin"),
                "password": os.getenv("SOLACE_PASSWORD", "admin")
            }
        
        # Build Solace messaging service
        self.messaging_service = service.MessagingServiceBuilder() \
            .from_properties({
                "solace.messaging.service.host": solace_config["host"],
                "solace.messaging.service.vpn-name": solace_config["vpn"],
                "solace.messaging.authentication.scheme": "AUTHENTICATION_SCHEME_BASIC",
                "solace.messaging.authentication.basic.username": solace_config["username"],
                "solace.messaging.authentication.basic.password": solace_config["password"]
            }) \
            .build()
        
        self.messaging_service.connect()
        
        # Create publisher for sending tasks
        self.publisher = self.messaging_service.create_persistent_message_publisher_builder() \
            .build()
        self.publisher.start()
        
        # Create receiver for collecting results
        self.receiver = self.messaging_service.create_persistent_message_receiver_builder() \
            .with_subscriptions([Topic.of("hackathon/results/>")]) \
            .build()
        self.receiver.start()
        
        self.results = {}
        
    async def analyze_repository(self, repo: Repository) -> Repository:
        """
        Publish repository analysis task to Solace topic
        Agents subscribed to the topic will process it
        """
        print(f"📡 Publishing analysis task for: {repo.name}")
        
        # Create task message
        task = {
            "task_id": f"{repo.name}_{asyncio.get_event_loop().time()}",
            "repository": asdict(repo),
            "timestamp": asyncio.get_event_loop().time()
        }
        
        # Publish to topic that all agents subscribe to
        topic = Topic.of(f"hackathon/analyze/repo/{repo.name}")
        message = self.publisher.message_builder() \
            .with_property("task_type", "analyze") \
            .with_property("repo_name", repo.name) \
            .build(json.dumps(task))
        
        self.publisher.publish(message, topic)
        
        # Wait for all three agents to respond
        return await self._wait_for_results(repo.name, timeout=5.0)
    
    async def _wait_for_results(self, repo_name: str, timeout: float = 5.0) -> Repository:
        """
        Wait for all agents to publish their results
        """
        expected_agents = ["ai_detector", "complexity_analyzer", "hackathon_evaluator"]
        received = set()
        start_time = asyncio.get_event_loop().time()
        
        while len(received) < len(expected_agents):
            if asyncio.get_event_loop().time() - start_time > timeout:
                print(f"⚠️ Timeout waiting for agents: {expected_agents - received}")
                break
            
            # Check for messages
            message = self.receiver.receive_message(timeout=100)
            if message:
                payload = json.loads(message.get_payload_as_string())
                agent_type = message.get_property("agent_type")
                
                if payload.get("repo_name") == repo_name:
                    received.add(agent_type)
                    self._process_agent_result(repo_name, agent_type, payload)
            
            await asyncio.sleep(0.1)
        
        return self._aggregate_results(repo_name)
    
    def _process_agent_result(self, repo_name: str, agent_type: str, result: Dict):
        """Store agent result"""
        if repo_name not in self.results:
            self.results[repo_name] = {}
        self.results[repo_name][agent_type] = result
    
    def _aggregate_results(self, repo_name: str) -> Repository:
        """Combine all agent results into final repository analysis"""
        # Implementation to merge results
        pass


class SolaceAgent:
    """
    Base class for Solace-connected agents
    Agents subscribe to tasks and publish results
    """
    
    def __init__(self, agent_name: str, agent_type: str, solace_config: Dict[str, str]):
        self.agent_name = agent_name
        self.agent_type = agent_type
        
        # Connect to Solace
        self.messaging_service = service.MessagingServiceBuilder() \
            .from_properties({
                "solace.messaging.service.host": solace_config["host"],
                "solace.messaging.service.vpn-name": solace_config["vpn"],
                "solace.messaging.authentication.basic.username": solace_config["username"],
                "solace.messaging.authentication.basic.password": solace_config["password"]
            }) \
            .build()
        
        self.messaging_service.connect()
        
        # Subscribe to task topics
        self.receiver = self.messaging_service.create_persistent_message_receiver_builder() \
            .with_subscriptions([Topic.of("hackathon/analyze/repo/>")]) \
            .build()
        
        # Publisher for results
        self.publisher = self.messaging_service.create_persistent_message_publisher_builder() \
            .build()
        
    async def start(self):
        """Start listening for tasks"""
        self.receiver.start()
        self.publisher.start()
        
        print(f"🤖 {self.agent_name} listening for tasks...")
        
        while True:
            message = self.receiver.receive_message(timeout=1000)
            if message:
                task = json.loads(message.get_payload_as_string())
                result = await self.process_task(task)
                await self.publish_result(result)
    
    async def process_task(self, task: Dict) -> Dict:
        """Override in subclasses to implement agent logic"""
        raise NotImplementedError
    
    async def publish_result(self, result: Dict):
        """Publish analysis result back to orchestrator"""
        topic = Topic.of(f"hackathon/results/{self.agent_type}/{result['repo_name']}")
        message = self.publisher.message_builder() \
            .with_property("agent_type", self.agent_type) \
            .with_property("agent_name", self.agent_name) \
            .build(json.dumps(result))
        
        self.publisher.publish(message, topic)


# Example: AI Detector as a Solace Service
class SolaceAIDetectorAgent(SolaceAgent):
    """AI Detection agent running as independent Solace service"""
    
    def __init__(self, solace_config):
        super().__init__("AIDetector", "ai_detector", solace_config)
    
    async def process_task(self, task: Dict) -> Dict:
        """Analyze repository for AI/ML content"""
        repo = task["repository"]
        
        ai_keywords = ["ai", "ml", "llm", "gpt", "neural", "transformer"]
        text = f"{repo['description']} {' '.join(repo['topics'])}".lower()
        
        score = sum(10 for keyword in ai_keywords if keyword in text)
        
        return {
            "repo_name": repo["name"],
            "agent_type": self.agent_type,
            "ai_score": min(score, 100),
            "is_ai_project": score > 20,
            "timestamp": asyncio.get_event_loop().time()
        }


def run_with_solace():
    """
    Example of running the analyzer with Solace PubSub+
    
    This would typically run as separate microservices:
    1. Orchestrator service
    2. AI Detector service  
    3. Complexity Analyzer service
    4. Hackathon Evaluator service
    
    Each can scale independently!
    """
    
    # Start agent services (these would be separate processes/containers)
    print("🚀 Starting Solace Agent Mesh...")
    
    # In production, each agent runs in its own process/container:
    # - docker run ai-detector-agent
    # - docker run complexity-agent  
    # - docker run hackathon-agent
    
    # Orchestrator publishes tasks
    orchestrator = SolaceOrchestrator()
    
    # Analyze repositories through event mesh
    for repo in fetch_repositories():
        orchestrator.analyze_repository(repo)
    
    print("✅ Analysis complete via Solace PubSub+ event mesh!")


"""
Key Differences with Solace:

1. **Decoupled Architecture**: 
   - Current: Orchestrator directly calls agent.analyze()
   - Solace: Orchestrator publishes to topic, agents subscribe

2. **Scalability**:
   - Current: Single Python process, limited by one machine
   - Solace: Each agent can run on different machines, auto-scale

3. **Resilience**:
   - Current: If one agent fails, whole analysis fails
   - Solace: Failed agents can retry, others continue

4. **Real-time**:
   - Current: Batch processing
   - Solace: Stream processing with real-time events

5. **Monitoring**:
   - Current: Basic logging
   - Solace: Full event tracking, replay, analytics

To use this with Solace Cloud:
1. Sign up at https://solace.com/try-it-now/
2. Get connection details
3. Install: pip install solace-pubsubplus
4. Run agents as separate services
"""