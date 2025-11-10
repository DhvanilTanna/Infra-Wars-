#!/usr/bin/env python3
"""
Test Player vs AI mode to identify issues
"""

import requests
import json
import time

BASE_URL = "http://localhost:5001"

def test_player_vs_ai_terraform():
    """Test Player vs AI with Terraform"""
    print("=== TESTING Player vs AI with Terraform ===")
    
    session = requests.Session()
    
    try:
        # Test 1: Start briefing
        print("1. Testing start briefing...")
        response = session.post(f"{BASE_URL}/player_vs_ai/start_briefing")
        print(f"Start briefing status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Briefing started successfully")
            print(f"Mission: {data.get('mission_name', 'N/A')}")
            print(f"Theme: {data.get('theme', 'N/A')}")
        else:
            print(f"❌ Failed to start briefing: {response.text}")
            return
        
        # Test 2: Start analysis
        print("\n2. Testing start analysis...")
        response = session.post(f"{BASE_URL}/player_vs_ai/start_analysis")
        print(f"Start analysis status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Analysis started successfully")
            print(f"Infrastructure generated: {len(data.get('infrastructure', ''))} characters")
        else:
            print(f"❌ Failed to start analysis: {response.text}")
            return
        
        # Test 3: Run investigation command
        print("\n3. Testing investigation command...")
        response = session.post(f"{BASE_URL}/player_vs_ai/run_command", 
                               json={"command": "ls -la"})
        print(f"Run command status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Command executed successfully")
            print(f"Output: {data.get('output', 'N/A')[:100]}...")
        else:
            print(f"❌ Failed to run command: {response.text}")
        
        # Test 4: Get defense options
        print("\n4. Testing get defense options...")
        response = session.post(f"{BASE_URL}/player_vs_ai/get_defense_options")
        print(f"Get defense options status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Defense options retrieved successfully")
            print(f"Options available: {len(data.get('options', []))}")
            
            # Test 5: Execute decision
            if data.get('options'):
                print("\n5. Testing execute decision...")
                response = session.post(f"{BASE_URL}/player_vs_ai/execute_decision", 
                                       json={
                                           "chosen_option_id": 0,
                                           "response_time": 30.0
                                       })
                print(f"Execute decision status: {response.status_code}")
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"✅ Decision executed successfully")
                    print(f"Result: {data.get('result', 'N/A')}")
                else:
                    print(f"❌ Failed to execute decision: {response.text}")
        else:
            print(f"❌ Failed to get defense options: {response.text}")
        
        # Test 6: Get statistics
        print("\n6. Testing get statistics...")
        response = session.get(f"{BASE_URL}/player_vs_ai/get_statistics")
        print(f"Get statistics status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Statistics retrieved successfully")
            print(f"Rounds completed: {data.get('rounds_completed', 0)}")
        else:
            print(f"❌ Failed to get statistics: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

def test_player_vs_ai_kubernetes():
    """Test Player vs AI with Kubernetes"""
    print("\n=== TESTING Player vs AI with Kubernetes ===")
    
    session = requests.Session()
    
    try:
        # Set technology to kubernetes in session
        session.get(f"{BASE_URL}/technology_selection/kubernetes/player_vs_ai")
        
        # Test briefing with Kubernetes
        print("1. Testing Kubernetes briefing...")
        response = session.post(f"{BASE_URL}/player_vs_ai/start_briefing")
        print(f"Kubernetes briefing status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Kubernetes briefing started successfully")
            print(f"Mission: {data.get('mission_name', 'N/A')}")
        else:
            print(f"❌ Failed to start Kubernetes briefing: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def main():
    print("Testing Player vs AI mode...")
    print("Make sure the server is running on localhost:5001")
    print()
    
    # Test both technologies
    test_player_vs_ai_terraform()
    test_player_vs_ai_kubernetes()
    
    print("\n" + "=" * 50)
    print("✅ TESTING COMPLETE!")

if __name__ == "__main__":
    main()
