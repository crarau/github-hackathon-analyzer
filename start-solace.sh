#!/bin/bash

echo "🚀 GitHub Hackathon Analyzer - Solace Edition"
echo "=============================================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if docker-compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ docker-compose is not installed. Please install docker-compose first."
    exit 1
fi

# Load environment variables if .env exists
if [ -f .env ]; then
    echo "📝 Loading environment variables from .env"
    export $(cat .env | grep -v '^#' | xargs)
else
    echo "⚠️  No .env file found. Using defaults."
fi

# Start only Solace first
echo ""
echo "🔧 Starting Solace PubSub+ broker..."
docker-compose up -d solace

# Wait for Solace to be ready
echo "⏳ Waiting for Solace to be ready (30 seconds)..."
sleep 30

# Check if Solace is healthy
echo "🔍 Checking Solace health..."
curl -f http://localhost:8080 > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "✅ Solace is ready!"
    echo "   Admin Console: http://localhost:8080"
    echo "   Username: admin"
    echo "   Password: admin"
else
    echo "⚠️  Solace might still be starting..."
fi

echo ""
echo "🤖 Starting Agent Services..."
echo "   • AI Detector Agents (2 instances)"
echo "   • Complexity Analyzer Agents (2 instances)"
echo "   • Hackathon Evaluator Agents (2 instances)"

# Start agent services
docker-compose up -d ai-detector complexity-analyzer hackathon-evaluator

# Wait for agents to connect
echo "⏳ Waiting for agents to connect (10 seconds)..."
sleep 10

echo ""
echo "🎯 Starting Orchestrator..."
docker-compose up -d orchestrator

echo ""
echo "✅ All services started!"
echo ""
echo "📊 View logs:"
echo "   • All services: docker-compose logs -f"
echo "   • Orchestrator: docker-compose logs -f orchestrator"
echo "   • Agents: docker-compose logs -f ai-detector"
echo ""
echo "🔍 Monitor:"
echo "   • Solace Admin: http://localhost:8080"
echo "   • Container status: docker-compose ps"
echo ""
echo "🛑 To stop: ./stop-solace.sh or docker-compose down"
echo ""
echo "🚀 System is ready for massive scale!"
echo "   Scale agents: docker-compose up --scale ai-detector=10 -d"