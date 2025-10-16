#!/usr/bin/env python3
"""
Deploy Deep Research Agent workflow to n8n
Loads credentials from .env file
"""

import json
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv


def load_workflow(file_path: str) -> dict:
    """Load and validate workflow JSON file."""
    try:
        with open(file_path, "r") as f:
            workflow = json.load(f)

        # Validate required fields
        if "name" not in workflow:
            raise ValueError("Workflow missing 'name' field")
        if "nodes" not in workflow:
            raise ValueError("Workflow missing 'nodes' field")

        print(f"✅ Loaded workflow: {workflow['name']}")
        print(f"   Nodes: {len(workflow.get('nodes', []))}")
        return workflow

    except FileNotFoundError:
        print(f"❌ Error: Workflow file not found: {file_path}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"❌ Error: Invalid JSON in workflow file: {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


def deploy_workflow(api_url: str, api_key: str, workflow: dict) -> dict:
    """Deploy workflow to n8n instance."""
    # Ensure API URL doesn't end with slash
    api_url = api_url.rstrip("/")
    endpoint = f"{api_url}/api/v1/workflows"

    headers = {
        "X-N8N-API-KEY": api_key,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    try:
        print(f"\n🚀 Deploying to: {api_url}")
        response = requests.post(endpoint, json=workflow, headers=headers, timeout=30)

        if response.status_code == 200 or response.status_code == 201:
            result = response.json()
            workflow_id = result.get("id", "unknown")
            workflow_url = f"{api_url}/workflow/{workflow_id}"

            print(f"\n✅ Deployment successful!")
            print(f"   Workflow ID: {workflow_id}")
            print(f"   URL: {workflow_url}")
            print(f"\n📝 Next steps:")
            print(f"   1. Open the workflow in n8n")
            print(f"   2. Configure credentials:")
            print(f"      - OpenAI API Key (required)")
            print(f"      - Qdrant connection (required)")
            print(f"      - Serper API Key (optional)")
            print(f"   3. Save and test the workflow")

            return result
        else:
            print(f"\n❌ Deployment failed!")
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.text}")
            sys.exit(1)

    except requests.exceptions.Timeout:
        print(f"\n❌ Error: Request timed out after 30 seconds")
        print(f"   Check if your n8n instance is accessible: {api_url}")
        sys.exit(1)
    except requests.exceptions.ConnectionError:
        print(f"\n❌ Error: Could not connect to n8n instance")
        print(f"   Check if the URL is correct: {api_url}")
        sys.exit(1)
    except requests.exceptions.RequestException as e:
        print(f"\n❌ Error: Request failed: {e}")
        sys.exit(1)


def main():
    """Main deployment function."""
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║     DEEP RESEARCH AGENT - N8N DEPLOYMENT                     ║")
    print("╚══════════════════════════════════════════════════════════════╝\n")

    # Load environment variables from .env
    env_file = Path(__file__).parent / ".env"
    if env_file.exists():
        print(f"📁 Loading credentials from: {env_file}")
        load_dotenv(env_file)
    else:
        print(f"⚠️  No .env file found at: {env_file}")
        print(f"   Create one with:")
        print(f"   N8N_API_URL=https://your-n8n-instance.com")
        print(f"   N8N_API_KEY=your-api-key-here\n")

    # Get credentials
    api_url = os.getenv("N8N_API_URL")
    api_key = os.getenv("N8N_API_KEY")

    # Validate credentials
    if not api_url:
        print("❌ Error: N8N_API_URL not set")
        print("   Add it to .env file or set as environment variable")
        sys.exit(1)

    if not api_key:
        print("❌ Error: N8N_API_KEY not set")
        print("   Add it to .env file or set as environment variable")
        sys.exit(1)

    # Load workflow
    workflow_file = Path(__file__).parent / "deep-research-agent.json"
    workflow = load_workflow(str(workflow_file))

    # Clean workflow for API submission (remove extra fields)
    clean_workflow = {
        "name": workflow["name"],
        "nodes": workflow["nodes"],
        "connections": workflow["connections"],
        "settings": workflow.get("settings", {}),
    }

    # Deploy
    deploy_workflow(api_url, api_key, clean_workflow)


if __name__ == "__main__":
    main()
