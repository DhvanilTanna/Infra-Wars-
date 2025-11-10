#!/usr/bin/env python3
"""
Test script to verify Terraform mode works in all game modes via web endpoints
"""

import requests
import json
import time

BASE_URL = "http://localhost:5001"

def test_terraform_ai_vs_ai():
    """Test AI vs AI mode with Terraform"""
    print("=== TESTING AI vs AI with Terraform ===")
    
    # Create a session to maintain cookies
    session = requests.Session()
    
    try:
        # Set technology to terraform
        print("1. Setting technology to Terraform...")
        response = session.post(f"{BASE_URL}/set_technology", 
                               json={"technology": "terraform"})
        print(f"   Status: {response.status_code}")
        
        # Test getting a round
        print("2. Testing AI vs AI round generation...")
        response = session.get(f"{BASE_URL}/ai_vs_ai_edu_round/1")
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Round data received: {len(str(data))} characters")
            
            # Check for Terraform-specific content
            infrastructure = data.get('infrastructure', {})
            if isinstance(infrastructure, dict):
                tf_files = [k for k in infrastructure.keys() if k.endswith('.tf')]
                yaml_files = [k for k in infrastructure.keys() if k.endswith(('.yaml', '.yml'))]
                print(f"   Terraform files: {len(tf_files)} - {tf_files[:3] if tf_files else 'None'}")
                print(f"   YAML files: {len(yaml_files)} - {yaml_files[:3] if yaml_files else 'None'}")
                
                if tf_files and not yaml_files:
                    print("   ✅ AI vs AI Terraform mode working correctly")
                    return True
                else:
                    print("   ❌ AI vs AI Terraform mode not generating correct files")
                    return False
            else:
                print(f"   Infrastructure type: {type(infrastructure)}")
                if 'terraform {' in str(infrastructure):
                    print("   ✅ AI vs AI Terraform mode working correctly (string format)")
                    return True
                else:
                    print("   ❌ AI vs AI Terraform mode not generating Terraform content")
                    return False
        else:
            print(f"   ❌ Failed to get round data: {response.text}")
            return False
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def test_terraform_player_vs_ai():
    """Test Player vs AI mode with Terraform"""
    print("\n=== TESTING Player vs AI with Terraform ===")
    
    # Create a session to maintain cookies
    session = requests.Session()
    
    try:
        # Set technology to terraform
        print("1. Setting technology to Terraform...")
        response = session.post(f"{BASE_URL}/set_technology", 
                               json={"technology": "terraform"})
        print(f"   Status: {response.status_code}")
        
        # Test starting a briefing
        print("2. Testing Player vs AI briefing...")
        response = session.post(f"{BASE_URL}/player_vs_ai/start_briefing")
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   Briefing data received: {len(str(data))} characters")
            
            # Check for Terraform-specific content
            infrastructure = data.get('infrastructure', {})
            if isinstance(infrastructure, dict):
                tf_files = [k for k in infrastructure.keys() if k.endswith('.tf')]
                yaml_files = [k for k in infrastructure.keys() if k.endswith(('.yaml', '.yml'))]
                print(f"   Terraform files: {len(tf_files)} - {tf_files[:3] if tf_files else 'None'}")
                print(f"   YAML files: {len(yaml_files)} - {yaml_files[:3] if yaml_files else 'None'}")
                
                if tf_files and not yaml_files:
                    print("   ✅ Player vs AI Terraform mode working correctly")
                    return True
                else:
                    print("   ❌ Player vs AI Terraform mode not generating correct files")
                    return False
            else:
                print(f"   Infrastructure type: {type(infrastructure)}")
                if 'terraform {' in str(infrastructure):
                    print("   ✅ Player vs AI Terraform mode working correctly (string format)")
                    return True
                else:
                    print("   ❌ Player vs AI Terraform mode not generating Terraform content")
                    return False
        else:
            print(f"   ❌ Failed to get briefing data: {response.text}")
            return False
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def test_terraform_pvp():
    """Test PvP mode with Terraform"""
    print("\n=== TESTING PvP with Terraform ===")
    
    # Create a session to maintain cookies
    session = requests.Session()
    
    try:
        # Set technology to terraform
        print("1. Setting technology to Terraform...")
        response = session.post(f"{BASE_URL}/set_technology", 
                               json={"technology": "terraform"})
        print(f"   Status: {response.status_code}")
        
        # Test starting a PvP game
        print("2. Testing PvP game start...")
        response = session.post(f"{BASE_URL}/pvp/start_game")
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   PvP data received: {len(str(data))} characters")
            
            # Check for Terraform-specific content
            files = data.get('files', {})
            if files:
                tf_files = [k for k in files.keys() if k.endswith('.tf')]
                yaml_files = [k for k in files.keys() if k.endswith(('.yaml', '.yml'))]
                print(f"   Terraform files: {len(tf_files)} - {tf_files[:3] if tf_files else 'None'}")
                print(f"   YAML files: {len(yaml_files)} - {yaml_files[:3] if yaml_files else 'None'}")
                
                if tf_files and not yaml_files:
                    print("   ✅ PvP Terraform mode working correctly")
                    return True
                else:
                    print("   ❌ PvP Terraform mode not generating correct files")
                    return False
            else:
                print("   ❌ No files found in PvP response")
                return False
        else:
            print(f"   ❌ Failed to start PvP game: {response.text}")
            return False
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def main():
    print("Testing Terraform mode across all game modes...\n")
    
    # Wait a moment for server to be ready
    time.sleep(2)
    
    results = []
    results.append(test_terraform_ai_vs_ai())
    results.append(test_terraform_player_vs_ai())
    results.append(test_terraform_pvp())
    
    print(f"\n=== SUMMARY ===")
    print(f"AI vs AI Terraform: {'✅ PASS' if results[0] else '❌ FAIL'}")
    print(f"Player vs AI Terraform: {'✅ PASS' if results[1] else '❌ FAIL'}")
    print(f"PvP Terraform: {'✅ PASS' if results[2] else '❌ FAIL'}")
    
    if all(results):
        print("\n🎉 ALL TERRAFORM MODES WORKING CORRECTLY!")
        return True
    else:
        print(f"\n❌ {3 - sum(results)} mode(s) failed")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
