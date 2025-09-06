# 🚀 GitHub Hackathon Analyzer

An AI-powered swarm intelligence system that analyzes trending GitHub repositories to find the perfect projects for your next hackathon. Using parallel agent analysis and weighted scoring, it identifies the most suitable repositories from thousands of options in seconds.

## 🏆 Latest Top 10 Repositories for Hackathons

| Rank | Repository | Stars | Language | Score | Link |
|------|------------|-------|----------|-------|------|
| 1 | **semantic-router** | 675 | Python | 77.0 | [View →](https://github.com/vllm-project/semantic-router) |
| 2 | **youtu-agent** | 2,479 | Python | 73.5 | [View →](https://github.com/TencentCloudADP/youtu-agent) |
| 3 | **mobile-use** | 1,272 | Python | 67.5 | [View →](https://github.com/minitap-ai/mobile-use) |
| 4 | **osaurus** | 1,006 | Swift | 67.5 | [View →](https://github.com/dinoki-ai/osaurus) |
| 5 | **HunyuanWorld-Voyager** | 927 | Python | 65.5 | [View →](https://github.com/Tencent-Hunyuan/HunyuanWorld-Voyager) |
| 6 | **StableAvatar** | 840 | Python | 65.5 | [View →](https://github.com/Francis-Rings/StableAvatar) |
| 7 | **spec-kit** | 2,534 | Python | 64.5 | [View →](https://github.com/github/spec-kit) |
| 8 | **ccstatusline** | 994 | TypeScript | 60.5 | [View →](https://github.com/sirmalloc/ccstatusline) |
| 9 | **streamdown** | 2,224 | TypeScript | 60.0 | [View →](https://github.com/vercel/streamdown) |
| 10 | **gonzo** | 1,188 | Go | 59.5 | [View →](https://github.com/control-theory/gonzo) |

## 🔄 How It Works - System Architecture

```mermaid
graph TB
    Start([User Starts Analyzer]) --> ENV[Load .env File]
    ENV --> |API Keys| GH[GitHub Fetcher]
    
    GH --> |Fetch Trending| API[GitHub API]
    API --> |Returns 30-50 repos| REPOS[(Repository List)]
    
    REPOS --> ORCH[Swarm Orchestrator]
    
    ORCH --> |Parallel Analysis| SWARM{Agent Swarm}
    
    SWARM --> AI1[AIDetectorAgent]
    SWARM --> AI2[ComplexityAnalyzerAgent]
    SWARM --> AI3[HackathonSuitabilityAgent]
    
    AI1 --> |AI Score 0-100| SCORES1[AI/ML Detection]
    AI2 --> |Complexity 0-100| SCORES2[Difficulty Analysis]
    AI3 --> |Hackathon 0-100| SCORES3[Suitability Check]
    
    SCORES1 --> AGG[Score Aggregation]
    SCORES2 --> AGG
    SCORES3 --> AGG
    
    AGG --> |High Scores > 50| CLAUDE{Claude AI Deep Analysis?}
    CLAUDE --> |Yes| DEEP[Deep Insights]
    CLAUDE --> |No| SKIP[Skip AI]
    
    DEEP --> REC[Recommender Engine]
    SKIP --> REC
    
    REC --> |Ranking Algorithm| RANK[Final Rankings]
    
    RANK --> CAT{Categorization}
    CAT --> |Top 10| TOP[Top Overall]
    CAT --> |AI Score > 50| AIPROJECTS[Best AI Projects]
    CAT --> |Complexity < 50| EASY[Easiest to Build]
    CAT --> |Stars < 5000| GEMS[Hidden Gems]
    
    TOP --> OUTPUT[Display Results]
    AIPROJECTS --> OUTPUT
    EASY --> OUTPUT
    GEMS --> OUTPUT
    
    OUTPUT --> JSON[(Save to JSON)]
    OUTPUT --> TERMINAL[Terminal Output]
```

## 🎯 What It Does

This tool uses a **swarm of specialized agents** to:
1. **Fetch** the top 50 trending GitHub repositories from the last 30 days
2. **Analyze** each repo across multiple dimensions using parallel agents
3. **Rank** repositories based on hackathon suitability
4. **Recommend** the best projects categorized by your needs

## 🐝 The Agent Swarm

### Specialized Agents:
- **AIDetectorAgent**: Identifies AI/ML projects by scanning keywords, topics, and languages
- **ComplexityAnalyzerAgent**: Evaluates implementation difficulty based on language, topics, and architecture
- **HackathonSuitabilityAgent**: Scores repos on hackathon-friendliness (time constraints, popularity, trendiness)

### Orchestrator:
- Coordinates all agents to work in parallel
- Optional AI deep-dive analysis for promising projects
- Aggregates multi-dimensional scoring

## 📊 Ranking Criteria

Each repository is scored on:
- **AI Score** (0-100): How AI/ML-focused is the project?
- **Complexity Score** (0-100): How difficult to implement?
- **Hackathon Score** (0-100): How suitable for 24-hour hackathon?

Final ranking uses weighted scoring:
- 50% Hackathon suitability
- 30% AI/ML relevance (trending topic)
- 20% Inverse complexity (easier is better)

## 🚀 Quick Start

### Prerequisites
```bash
pip install requests anthropic
```

### Optional: Set API Keys
```bash
export GITHUB_TOKEN="your_github_token"  # For higher rate limits
export ANTHROPIC_API_KEY="your_api_key"  # For AI deep analysis
```

### Run the Analyzer
```bash
python3 github_analyzer.py
```

## 📈 Output

The analyzer provides:

### 1. Top 10 Overall Recommendations
Best balanced projects for hackathons

### 2. Best AI/ML Projects
Highest scoring AI-focused repositories

### 3. Easiest to Implement
Low complexity projects perfect for quick builds

### 4. Hidden Gems
Low-star count but high potential projects

### Example Output:
```
🏆 TOP 10 HACKATHON RECOMMENDATIONS:
----------------------------------------

1. gpt-engineer ⭐ 45234
   Language: Python
   Scores: Hackathon=85, AI=90, Complexity=60
   Final Score: 78.5
   Why: AI/ML project - trending topic, Hackathon-friendly language: Python

2. open-interpreter ⭐ 23456
   Language: Python
   Scores: Hackathon=80, AI=85, Complexity=55
   Final Score: 75.0
   Why: Recently active, AI topic, Good popularity range
```

## 🔧 Customization

### Modify Analysis Criteria
Edit the agent classes in `github_analyzer.py`:
- Adjust keyword lists for AI detection
- Change complexity scoring for languages
- Modify hackathon suitability factors

### Change Repository Count
```python
repos = fetcher.fetch_trending_repos(days=30, limit=100)  # Fetch more repos
```

### Adjust Time Range
```python
repos = fetcher.fetch_trending_repos(days=7, limit=50)  # Last week only
```

## 💡 How It Works

1. **GitHub API** fetches trending repositories
2. **Parallel Analysis** - all agents analyze each repo simultaneously
3. **Score Aggregation** - combine scores from all agents
4. **AI Enhancement** (optional) - Claude provides deeper insights
5. **Smart Ranking** - weighted scoring for hackathon relevance
6. **Categorized Output** - organized recommendations by type

## 📝 Output Files

Results are saved to `analysis_results.json` with:
- Timestamp of analysis
- Complete scores for each repository
- Categorized recommendations
- Direct GitHub URLs

## 🎯 Perfect For

- **Hackathon Participants**: Find projects to fork/extend
- **Team Leads**: Discover trending tech for hackathon ideas  
- **Developers**: Stay updated on hot GitHub projects
- **AI Enthusiasts**: Find the latest AI/ML repositories

## 🚦 Rate Limits

- Without GitHub token: 60 requests/hour
- With GitHub token: 5000 requests/hour
- Anthropic API: Based on your plan

## 🤝 Contributing

Feel free to add more analysis agents or ranking criteria!

## 📄 License

MIT - Use freely for your hackathon success!