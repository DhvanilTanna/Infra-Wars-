#!/usr/bin/env python3
"""
Demo script to test the PvP chatbot validation system for your presentation
"""

import requests
import json
import time

BASE_URL = "http://localhost:5001"

def test_chatbot_validation():
    """Test the chatbot validation system for both teams"""
    print("🎮 DEMO: PvP Chatbot Validation System")
    print("=" * 50)
    
    session = requests.Session()
    
    # Start the game first
    print("1. Starting PvP game...")
    response = session.post(f"{BASE_URL}/pvp/start_game")
    if response.status_code != 200:
        print(f"❌ Failed to start game: {response.text}")
        return
    
    print("✅ Game started successfully!")
    
    # Test Blue Team (Defense) Suggestions
    print("\n🔵 BLUE TEAM (Defense) Suggestions:")
    print("-" * 40)
    
    blue_suggestions = [
        # Good suggestions (should get points) - based on the feedback examples
        "restrict SSH to specific IP ranges instead of allowing 0.0.0.0/0",
        "enable firewall logging and monitoring for better security",
        "implement disk encryption to protect data at rest",
        "update the firewall rules to restrict access to only necessary ports",

        # Poor suggestions (should get low/no points)
        "make it better",
        "fix the code"
    ]
    
    for i, suggestion in enumerate(blue_suggestions, 1):
        print(f"\n{i}. Testing: '{suggestion}'")
        
        response = session.post(f"{BASE_URL}/pvp/validate_suggestion", json={
            "player_id": "blue_demo_player",
            "team": "blue",
            "suggestion": suggestion,
            "current_file": "main.tf"
        })
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print(f"   ✅ {data['response']}")
                print(f"   📊 Points: {data['points_awarded']}, Team Score: {data['team_score']}")
                print(f"   🏷️  Category: {data.get('category', 'N/A')}")
            else:
                print(f"   ❌ {data.get('error', 'Unknown error')}")
        else:
            print(f"   ❌ HTTP Error: {response.status_code}")
    
    # Test Red Team (Attack) Suggestions  
    print("\n🔴 RED TEAM (Attack) Suggestions:")
    print("-" * 40)
    
    red_suggestions = [
        # Good suggestions (should get points) - based on the feedback examples
        "SSH port 22 is open to the internet allowing unauthorized access",
        "firewall allows all traffic from 0.0.0.0/0 which is a security risk",
        "no encryption enabled for storage making data vulnerable",
        "database port is exposed without proper access controls",

        # Poor suggestions (should get low/no points)
        "hack it",
        "break the system"
    ]
    
    for i, suggestion in enumerate(red_suggestions, 1):
        print(f"\n{i}. Testing: '{suggestion}'")
        
        response = session.post(f"{BASE_URL}/pvp/validate_suggestion", json={
            "player_id": "red_demo_player", 
            "team": "red",
            "suggestion": suggestion,
            "current_file": "main.tf"
        })
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print(f"   ✅ {data['response']}")
                print(f"   📊 Points: {data['points_awarded']}, Team Score: {data['team_score']}")
                print(f"   🏷️  Category: {data.get('category', 'N/A')}")
            else:
                print(f"   ❌ {data.get('error', 'Unknown error')}")
        else:
            print(f"   ❌ HTTP Error: {response.status_code}")

def test_ai_assistance():
    """Test the AI assistance feature"""
    print("\n🤖 AI ASSISTANCE DEMO:")
    print("-" * 30)
    
    session = requests.Session()
    
    # Test Blue Team AI assistance
    print("\n🔵 Blue Team AI Help:")
    response = session.post(f"{BASE_URL}/pvp/ai_assistance", json={
        "player_id": "blue_demo_player",
        "team": "blue", 
        "query": "How do I secure a database connection in Terraform?"
    })
    
    if response.status_code == 200:
        data = response.json()
        if data.get('success'):
            print(f"   AI: {data['response']}")
        else:
            print(f"   ❌ {data.get('error')}")
    
    # Test Red Team AI assistance
    print("\n🔴 Red Team AI Help:")
    response = session.post(f"{BASE_URL}/pvp/ai_assistance", json={
        "player_id": "red_demo_player",
        "team": "red",
        "query": "What vulnerabilities should I look for in cloud infrastructure?"
    })
    
    if response.status_code == 200:
        data = response.json()
        if data.get('success'):
            print(f"   AI: {data['response']}")
        else:
            print(f"   ❌ {data.get('error')}")

def main():
    print("🚀 Starting Chatbot Demo for Presentation")
    print("Make sure the server is running on localhost:5001")
    print()
    
    try:
        test_chatbot_validation()
        test_ai_assistance()
        
        print("\n" + "=" * 50)
        print("✅ DEMO COMPLETE!")
        print("\nFor your presentation, you can:")
        print("1. Join as Red Team and say: 'exploit the SQL injection vulnerability'")
        print("2. Join as Blue Team and say: 'fix the database by enabling encryption'")
        print("3. The chatbot will validate and award points!")
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
