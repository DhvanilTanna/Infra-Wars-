#!/usr/bin/env python3
"""
Debug script to see what's actually being returned by Terraform endpoints
"""

import requests
import json
import time

BASE_URL = "http://localhost:5001"

def debug_ai_vs_ai():
    """Debug AI vs AI response"""
    print("=== DEBUGGING AI vs AI ===")
    
    session = requests.Session()
    
    try:
        response = session.get(f"{BASE_URL}/ai_vs_ai_edu_round/1")
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response keys: {list(data.keys())}")
            
            infrastructure = data.get('infrastructure', {})
            print(f"Infrastructure type: {type(infrastructure)}")
            
            if isinstance(infrastructure, dict):
                print(f"Infrastructure keys: {list(infrastructure.keys())}")
                for key, value in infrastructure.items():
                    print(f"  {key}: {type(value)} - {len(str(value))} chars")
            else:
                print(f"Infrastructure content (first 200 chars): {str(infrastructure)[:200]}")
                
    except Exception as e:
        print(f"Error: {e}")

def debug_player_vs_ai():
    """Debug Player vs AI response"""
    print("\n=== DEBUGGING Player vs AI ===")
    
    session = requests.Session()
    
    try:
        response = session.post(f"{BASE_URL}/player_vs_ai/start_briefing")
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response keys: {list(data.keys())}")
            
            infrastructure = data.get('infrastructure', {})
            print(f"Infrastructure type: {type(infrastructure)}")
            
            if isinstance(infrastructure, dict):
                print(f"Infrastructure keys: {list(infrastructure.keys())}")
                for key, value in infrastructure.items():
                    print(f"  {key}: {type(value)} - {len(str(value))} chars")
            else:
                print(f"Infrastructure content (first 200 chars): {str(infrastructure)[:200]}")
                
    except Exception as e:
        print(f"Error: {e}")

def debug_pvp():
    """Debug PvP response"""
    print("\n=== DEBUGGING PvP ===")
    
    session = requests.Session()
    
    try:
        response = session.post(f"{BASE_URL}/pvp/start_game")
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response keys: {list(data.keys())}")
            
            files = data.get('files', {})
            print(f"Files type: {type(files)}")
            
            if isinstance(files, dict):
                print(f"Files keys: {list(files.keys())}")
                for key, value in files.items():
                    print(f"  {key}: {type(value)} - {len(str(value))} chars")
            else:
                print(f"Files content: {files}")
                
    except Exception as e:
        print(f"Error: {e}")

def main():
    print("Debugging Terraform responses...\n")
    time.sleep(1)  # Wait for server
    
    debug_ai_vs_ai()
    debug_player_vs_ai()
    debug_pvp()

if __name__ == "__main__":
    main()
