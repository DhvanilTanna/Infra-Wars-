#!/usr/bin/env python3
"""
Test PvP Terraform mode using the correct endpoint
"""

import requests
import json
import time

BASE_URL = "http://localhost:5001"

def test_pvp_terraform_correct():
    """Test PvP with Terraform using the correct endpoints"""
    print("=== TESTING PvP with Terraform (CORRECT ENDPOINTS) ===")
    
    session = requests.Session()
    
    try:
        # Start the game
        response = session.post(f"{BASE_URL}/pvp/start_game")
        print(f"PvP start status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Start game response keys: {list(data.keys())}")
            
            repository_files_list = data.get('repository_files', [])
            print(f"Repository files list: {repository_files_list}")
            print(f"Number of files: {len(repository_files_list)}")
            
            # Now get the actual file contents
            files_response = session.get(f"{BASE_URL}/pvp/get_files")
            print(f"Get files status: {files_response.status_code}")
            
            if files_response.status_code == 200:
                files_data = files_response.json()
                actual_files = files_data.get('files', {})
                
                print(f"Actual files type: {type(actual_files)}")
                print(f"Actual files count: {len(actual_files)}")
                print(f"File names: {list(actual_files.keys())}")
                
                # Check if files contain Terraform content
                terraform_files = 0
                for filename, content in actual_files.items():
                    content_str = str(content).lower()
                    if 'terraform' in content_str or 'resource' in content_str:
                        terraform_files += 1
                        
                print(f"Terraform files found: {terraform_files}")
                
                if terraform_files > 0:
                    print("✅ PvP Terraform mode working!")
                    # Show sample content
                    first_file = list(actual_files.keys())[0]
                    print(f"Sample from {first_file}: {str(actual_files[first_file])[:200]}...")
                    
                    # Check file extensions
                    tf_files = [f for f in actual_files.keys() if f.endswith('.tf')]
                    yaml_files = [f for f in actual_files.keys() if f.endswith('.yaml')]
                    
                    print(f"Terraform files (.tf): {len(tf_files)}")
                    print(f"YAML files (.yaml): {len(yaml_files)}")
                    
                    if len(tf_files) > 0:
                        print("✅ Correct file types for Terraform mode!")
                    else:
                        print("❌ No .tf files found - might be generating wrong file types")
                        
                else:
                    print("❌ PvP Terraform mode not generating Terraform content")
                    for filename, content in actual_files.items():
                        print(f"  {filename}: {str(content)[:100]}...")
            else:
                print(f"❌ Failed to get files: {files_response.text}")
        else:
            print(f"❌ Failed to start PvP game: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

def main():
    print("Testing PvP Terraform mode with correct endpoints...\n")
    time.sleep(1)  # Wait for server
    
    test_pvp_terraform_correct()

if __name__ == "__main__":
    main()
