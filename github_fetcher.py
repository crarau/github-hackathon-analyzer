"""
GitHub API integration for fetching repository data
"""

import os
import requests
from datetime import datetime, timedelta
from typing import List
from dotenv import load_dotenv
from models import Repository

# Load environment variables
load_dotenv()


class GitHubFetcher:
    """Fetches trending repositories from GitHub"""
    
    def __init__(self):
        self.github_token = os.getenv("GITHUB_TOKEN", "")
        if not self.github_token:
            print("⚠️ Warning: No GITHUB_TOKEN found in .env file. Rate limits will apply.")
        
        self.headers = {
            "Accept": "application/vnd.github.v3+json"
        }
        if self.github_token:
            self.headers["Authorization"] = f"token {self.github_token}"
            print(f"✅ Using GitHub token (ending in ...{self.github_token[-4:]})")
    
    def fetch_trending_repos(self, days: int = 30, limit: int = 50) -> List[Repository]:
        """Fetch trending repositories from the last N days"""
        print(f"🔍 Fetching top {limit} trending repos from last {days} days...")
        
        # Calculate date range
        since_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
        
        # GitHub search API for trending repos
        url = "https://api.github.com/search/repositories"
        params = {
            "q": f"created:>{since_date}",
            "sort": "stars",
            "order": "desc",
            "per_page": limit
        }
        
        try:
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            data = response.json()
            
            if "items" not in data or len(data["items"]) == 0:
                print("❌ No repositories found. Check your GitHub token or try different parameters.")
                return []
            
            repos = []
            for item in data.get("items", []):
                repo = Repository(
                    name=item["name"],
                    full_name=item["full_name"],
                    description=item.get("description", ""),
                    stars=item["stargazers_count"],
                    url=item["html_url"],
                    language=item.get("language", "Unknown"),
                    topics=item.get("topics", []),
                    created_at=item.get("created_at", ""),
                    pushed_at=item.get("pushed_at", "")
                )
                repos.append(repo)
            
            print(f"✅ Fetched {len(repos)} repositories")
            return repos
            
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 401:
                print("❌ GitHub token is invalid. Please check your .env file.")
            elif e.response.status_code == 403:
                print("❌ Rate limit exceeded. Please wait or add a valid GitHub token to .env")
            else:
                print(f"❌ HTTP Error: {e}")
            return []
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Error fetching repos: {e}")
            return []
    
    def fetch_readme(self, repo: Repository) -> str:
        """Fetch README content for a repository"""
        url = f"https://api.github.com/repos/{repo.full_name}/readme"
        
        try:
            response = requests.get(url, headers=self.headers)
            if response.status_code == 200:
                # Decode base64 content
                import base64
                content = base64.b64decode(response.json()["content"]).decode("utf-8")
                return content[:5000]  # Limit to 5000 chars
        except Exception as e:
            print(f"  ⚠️ Could not fetch README for {repo.name}: {e}")
        
        return ""
    
    def get_rate_limit_status(self):
        """Check GitHub API rate limit status"""
        url = "https://api.github.com/rate_limit"
        
        try:
            response = requests.get(url, headers=self.headers)
            data = response.json()
            
            core = data["rate"]
            search = data["resources"]["search"]
            
            print("\n📊 GitHub API Rate Limits:")
            print(f"  Core API: {core['remaining']}/{core['limit']} remaining")
            print(f"  Search API: {search['remaining']}/{search['limit']} remaining")
            
            if search["remaining"] < 10:
                print("  ⚠️ Warning: Low on search API calls!")
                
        except Exception as e:
            print(f"Could not fetch rate limit status: {e}")