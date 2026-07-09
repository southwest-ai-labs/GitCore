#!/usr/bin/env python3
"""
GitCore - Xavier Sync Script
Syncs DOCS/SRC documentation to Xavier Memory System

Usage:
    python sync-to-xavier.py sync [--project PROJECT]
    python sync-to-xavier.py query --query "search terms"
    python sync-to-xavier.py status
    python sync-to-xavier.py init
"""

import os
import sys
import json
import argparse
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional
import requests

# Configuration
DEFAULT_XAVIER_ENDPOINT = "http://localhost:8006"
DEFAULT_XAVIER_TOKEN = "8ae8b432a2f42cffcdf26838d9646ab429ca6582f593af66bd42e61dab6991f7"
DEFAULT_DOCS_PATH = "DOCS/SRC"
CONFIG_FILE = ".gitcore/xavier-config.json"


class XavierSync:
    """GitCore to Xavier synchronization"""
    
    def __init__(self, project_path: str = ".", config_path: str = None):
        self.project_path = Path(project_path)
        self.config = self._load_config(config_path)
        self.xavier_endpoint = self.config.get("xavier", {}).get("endpoint", DEFAULT_XAVIER_ENDPOINT)
        self.xavier_token = self.config.get("xavier", {}).get("token", DEFAULT_XAVIER_TOKEN)
        
    def _load_config(self, config_path: str = None) -> Dict:
        """Load configuration from xavier-config.json"""
        if config_path is None:
            config_path = self.project_path / CONFIG_FILE
        else:
            config_path = Path(config_path)
            
        if config_path.exists():
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            print(f"[WARNING] Config not found at {config_path}, using defaults")
            return {}
    
    def discover_src_documents(self) -> List[Dict[str, Any]]:
        """Discover all SRC documents in DOCS/SRC"""
        docs_path = self.project_path / self.config.get("sync", {}).get("docs_path", DEFAULT_DOCS_PATH)
        
        if not docs_path.exists():
            print(f"[ERROR] DOCS/SRC not found at {docs_path}")
            return []
        
        documents = []
        
        for md_file in docs_path.rglob("*.md"):
            # Skip hidden files
            if md_file.name.startswith('.'):
                continue
                
            # Read content
            try:
                content = md_file.read_text(encoding='utf-8')
            except Exception as e:
                print(f"[ERROR] Could not read {md_file}: {e}")
                continue
            
            # Extract metadata from frontmatter or filename
            doc_type = self._infer_doc_type(md_file.name)
            
            doc = {
                "doc_id": f"src:{self.project_path.name}:{md_file.stem}",
                "type": doc_type,
                "title": md_file.stem.replace("_", " ").title(),
                "content": content,
                "path": str(md_file.relative_to(self.project_path)),
                "module": self._infer_module(md_file),
                "status": "active",
                "tags": ["src", doc_type, self.project_path.name],
                "project_id": self.project_path.name,
                "repo_url": self._get_repo_url(),
                "sync_time": datetime.now().isoformat()
            }
            
            documents.append(doc)
            
        return documents
    
    def _infer_doc_type(self, filename: str) -> str:
        """Infer document type from filename"""
        filename_lower = filename.lower()
        
        if "requirements" in filename_lower:
            return "requirements"
        elif "non-functional" in filename_lower or "performance" in filename_lower:
            return "non_functional"
        elif "interface" in filename_lower or "api" in filename_lower:
            return "interface"
        elif "database" in filename_lower or "schema" in filename_lower:
            return "data_model"
        elif "glossary" in filename_lower or "definitions" in filename_lower:
            return "glossary"
        elif "architecture" in filename_lower:
            return "architecture"
        elif "index" in filename_lower:
            return "overview"
        else:
            return "general"
    
    def _infer_module(self, filepath: Path) -> str:
        """Infer module from path"""
        parts = filepath.parts
        if len(parts) > 1:
            # Check if there's a module folder
            for part in parts:
                if part not in ["DOCS", "SRC", "docs", "src"]:
                    return part
        return "core"
    
    def _get_repo_url(self) -> str:
        """Get repository URL from git config"""
        git_dir = self.project_path / ".git"
        if git_dir.exists():
            try:
                # Try to get remote URL
                config_file = self.project_path / ".git" / "config"
                if config_file.exists():
                    content = config_file.read_text(encoding='utf-8')
                    for line in content.split('\n'):
                        if 'url' in line.lower():
                            # Extract URL
                            parts = line.split('=')
                            if len(parts) > 1:
                                return parts[1].strip()
            except Exception:
                pass
        return "local"
    
    def sync_to_xavier(self, documents: List[Dict]) -> bool:
        """Sync documents to Xavier via MCP/REST"""
        print(f"[INFO] Syncing {len(documents)} documents to Xavier...")
        
        # Try MCP first, then REST
        if self.config.get("xavier", {}).get("mcp_enabled", False):
            return self._sync_via_mcp(documents)
        else:
            return self._sync_via_rest(documents)
    
    def _sync_via_mcp(self, documents: List[Dict]) -> bool:
        """Sync via MCP protocol"""
        print("[INFO] Attempting MCP sync...")
        # MCP implementation would go here
        # For now, fall back to REST
        return self._sync_via_rest(documents)
    
    def _sync_via_rest(self, documents: List[Dict]) -> bool:
        """Sync via REST API"""
        print("[INFO] Attempting REST sync...")
        
        # Try direct ingestion endpoint
        endpoints = [
            f"{self.xavier_endpoint}/memory/ingest",
            f"{self.xavier_endpoint}/api/ingest",
            f"{self.xavier_endpoint}/rag/ingest"
        ]
        
        headers = {
            "Authorization": f"Bearer {self.xavier_token}",
            "Content-Type": "application/json"
        }

        for endpoint in endpoints:
            try:
                response = requests.post(
                    endpoint,
                    json={"documents": documents},
                    headers=headers,
                    timeout=self.config.get("xavier", {}).get("timeout_seconds", 30)
                )
                
                if response.status_code in [200, 201]:
                    print(f"[OK] Synced to {endpoint}")
                    return True
                else:
                    print(f"[DEBUG] {endpoint} returned {response.status_code}")
                    
            except requests.exceptions.ConnectionError:
                print(f"[DEBUG] Could not connect to {endpoint}")
            except Exception as e:
                print(f"[DEBUG] Error at {endpoint}: {e}")
        
        # If no endpoint works, save locally as fallback
        print("[WARNING] Could not connect to Xavier, saving locally...")
        return self._save_local_fallback(documents)
    
    def _save_local_fallback(self, documents: List[Dict]) -> bool:
        """Save documents locally as fallback"""
        fallback_dir = self.project_path / ".gitcore" / "xavier-sync-cache"
        fallback_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        fallback_file = fallback_dir / f"sync_{timestamp}.json"
        
        with open(fallback_file, 'w', encoding='utf-8') as f:
            json.dump({
                "sync_time": datetime.now().isoformat(),
                "project": self.project_path.name,
                "documents": documents
            }, f, indent=2, ensure_ascii=False)
        
        print(f"[OK] Saved to {fallback_file}")
        return True
    
    def query_xavier(self, query: str, project_id: str = None) -> List[Dict]:
        """Query Xavier for context"""
        print(f"[INFO] Querying Xavier: {query}")
        
        if project_id is None:
            project_id = self.project_path.name
            
        # Try search endpoint
        endpoints = [
            f"{self.xavier_endpoint}/memory/search",
            f"{self.xavier_endpoint}/api/search",
            f"{self.xavier_endpoint}/rag/search"
        ]
        
        search_payload = {
            "query": query,
            "project_id": project_id,
            "limit": 5
        }
        
        headers = {
            "Authorization": f"Bearer {self.xavier_token}",
            "Content-Type": "application/json"
        }

        for endpoint in endpoints:
            try:
                response = requests.post(
                    endpoint,
                    json=search_payload,
                    headers=headers,
                    timeout=10
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return data.get("results", [])
                    
            except Exception as e:
                print(f"[DEBUG] Query failed at {endpoint}: {e}")
        
        print("[WARNING] Could not query Xavier, no results")
        return []
    
    def show_status(self):
        """Show sync status"""
        docs_path = self.project_path / self.config.get("sync", {}).get("docs_path", DEFAULT_DOCS_PATH)
        
        print(f"\n=== GitCore - Xavier Sync Status ===")
        print(f"Project: {self.project_path.name}")
        print(f"DOCS Path: {docs_path}")
        print(f"Xavier Endpoint: {self.xavier_endpoint}")
        
        if docs_path.exists():
            doc_count = len(list(docs_path.rglob("*.md")))
            print(f"SRC Documents: {doc_count}")
        else:
            print("SRC Documents: 0 (path not found)")
        
        # Check for cached syncs
        cache_dir = self.project_path / ".gitcore" / "xavier-sync-cache"
        if cache_dir.exists():
            cached = list(cache_dir.glob("*.json"))
            print(f"Cached Syncs: {len(cached)}")
        
        print("=====================================\n")


def main():
    parser = argparse.ArgumentParser(description="GitCore - Xavier Sync")
    parser.add_argument("command", choices=["sync", "query", "status", "init"],
                        help="Command to execute")
    parser.add_argument("--project", "-p", help="Project name")
    parser.add_argument("--query", "-q", help="Query string for search")
    parser.add_argument("--config", "-c", help="Path to config file")
    
    args = parser.parse_args()
    
    # Determine project path
    project_path = args.project if args.project else "."
    
    # Create sync instance
    sync = XavierSync(project_path, args.config)
    
    # Execute command
    if args.command == "sync":
        documents = sync.discover_src_documents()
        if documents:
            sync.sync_to_xavier(documents)
        else:
            print("[WARNING] No documents found to sync")
            
    elif args.command == "query":
        if not args.query:
            print("[ERROR] --query required for query command")
            sys.exit(1)
        results = sync.query_xavier(args.query, args.project)
        print(f"\n=== Query Results ===")
        for r in results:
            print(f"- {r.get('title', 'Unknown')}")
            print(f"  Score: {r.get('score', 'N/A')}")
            print(f"  {r.get('text', '')[:200]}...")
            print()
            
    elif args.command == "status":
        sync.show_status()
        
    elif args.command == "init":
        # Initialize project for Xavier sync
        config_path = Path(project_path) / CONFIG_FILE
        if config_path.exists():
            print(f"[INFO] Config already exists at {config_path}")
        else:
            print(f"[INFO] Would create config at {config_path}")
            print("[INFO] Run with default config")


if __name__ == "__main__":
    main()
