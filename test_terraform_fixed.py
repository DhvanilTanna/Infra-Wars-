#!/usr/bin/env python3
"""
Test Terraform mode after the fix
"""

import requests
import json
import time

BASE_URL = "http://localhost:5001"

def test_ai_vs_ai_terraform():
    """Test AI vs AI with Terraform"""
    print("=== TESTING AI vs AI with Terraform (FIXED) ===")
    
    session = requests.Session()
    
    try:
        # Reset the game first
        response = session.get(f"{BASE_URL}/ai_vs_ai_edu_reset")
        print(f"Reset status: {response.status_code}")
        
        # Test round 1
        response = session.get(f"{BASE_URL}/ai_vs_ai_edu_round/1")
        print(f"Round 1 status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            
            infrastructure_before = data.get('infrastructure_before', '')
            infrastructure_after = data.get('infrastructure_after', '')
            
            print(f"Infrastructure before type: {type(infrastructure_before)}")
            print(f"Infrastructure before length: {len(str(infrastructure_before))}")
            print(f"Infrastructure after type: {type(infrastructure_after)}")
            print(f"Infrastructure after length: {len(str(infrastructure_after))}")
            
            # Check if it contains Terraform content
            before_content = str(infrastructure_before).lower()
            after_content = str(infrastructure_after).lower()
            
            has_terraform_before = 'terraform' in before_content or 'resource' in before_content
            has_terraform_after = 'terraform' in after_content or 'resource' in after_content
            
            print(f"Has Terraform content before: {has_terraform_before}")
            print(f"Has Terraform content after: {has_terraform_after}")
            
            if has_terraform_before or has_terraform_after:
                print("✅ AI vs AI Terraform mode working!")
                print(f"Sample content: {str(infrastructure_before)[:200]}...")
            else:
                print("❌ AI vs AI Terraform mode not generating Terraform content")
                print(f"Before content: {infrastructure_before}")
                print(f"After content: {infrastructure_after}")
        else:
            print(f"❌ Failed to get round data: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def test_player_vs_ai_terraform():
    """Test Player vs AI with Terraform"""
    print("\n=== TESTING Player vs AI with Terraform (FIXED) ===")
    
    session = requests.Session()
    
    try:
        response = session.post(f"{BASE_URL}/player_vs_ai/start_briefing")
        print(f"Briefing status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            
            infrastructure = data.get('infrastructure', '')
            print(f"Infrastructure type: {type(infrastructure)}")
            print(f"Infrastructure length: {len(str(infrastructure))}")
            
            # Check if it contains Terraform content
            content = str(infrastructure).lower()
            has_terraform = 'terraform' in content or 'resource' in content
            
            print(f"Has Terraform content: {has_terraform}")
            
            if has_terraform:
                print("✅ Player vs AI Terraform mode working!")
                print(f"Sample content: {str(infrastructure)[:200]}...")
            else:
                print("❌ Player vs AI Terraform mode not generating Terraform content")
                print(f"Content: {infrastructure}")
        else:
            print(f"❌ Failed to get briefing data: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def test_pvp_terraform():
    """Test PvP with Terraform"""
    print("\n=== TESTING PvP with Terraform (FIXED) ===")
    
    session = requests.Session()
    
    try:
        response = session.post(f"{BASE_URL}/pvp/start_game")
        print(f"PvP start status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            
            repository_files = data.get('repository_files', {})
            print(f"Repository files type: {type(repository_files)}")
            print(f"Repository files count: {len(repository_files)}")
            
            if repository_files:
                print(f"File names: {list(repository_files.keys())}")
                
                # Check if files contain Terraform content
                terraform_files = 0
                for filename, content in repository_files.items():
                    content_str = str(content).lower()
                    if 'terraform' in content_str or 'resource' in content_str:
                        terraform_files += 1
                        
                print(f"Terraform files found: {terraform_files}")
                
                if terraform_files > 0:
                    print("✅ PvP Terraform mode working!")
                    # Show sample content
                    first_file = list(repository_files.keys())[0]
                    print(f"Sample from {first_file}: {str(repository_files[first_file])[:200]}...")
                else:
                    print("❌ PvP Terraform mode not generating Terraform content")
                    for filename, content in repository_files.items():
                        print(f"  {filename}: {str(content)[:100]}...")
            else:
                print("❌ PvP Terraform mode not generating any files")
                print(f"Response data: {data}")
        else:
            print(f"❌ Failed to start PvP game: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def main():
    print("Testing Terraform mode after fix...\n")
    time.sleep(1)  # Wait for server
    
    test_ai_vs_ai_terraform()
    test_player_vs_ai_terraform()
    test_pvp_terraform()
    
    print("\n=== SUMMARY ===")
    print("If all tests show ✅, then Terraform mode is working across all game modes!")

if __name__ == "__main__":
    main()
