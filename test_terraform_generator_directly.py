#!/usr/bin/env python3
"""
Test the TerraformGenerator directly to see if the new method works
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ai_agents.terraform_generator import TerraformGenerator
from ai_agents.kubernetes_generator import KubernetesGenerator
from ai_agents.vertex_client import VertexClient

def test_terraform_generator():
    """Test TerraformGenerator directly"""
    print("=== TESTING TerraformGenerator DIRECTLY ===")
    
    try:
        # Initialize the generator
        vertex_client = VertexClient()
        terraform_gen = TerraformGenerator(vertex_client)
        
        # Test the new generate_infrastructure method
        print("1. Testing generate_infrastructure method...")
        theme = "Exposed Database on the Internet"
        result = terraform_gen.generate_infrastructure(theme)
        
        print(f"Result type: {type(result)}")
        print(f"Result length: {len(str(result))} characters")
        print(f"First 200 chars: {str(result)[:200]}")
        
        if "terraform" in str(result).lower() or "resource" in str(result).lower():
            print("✅ TerraformGenerator.generate_infrastructure() working!")
        else:
            print("❌ TerraformGenerator.generate_infrastructure() not generating Terraform code")
            
        # Test the scenario method too
        print("\n2. Testing generate_infrastructure_scenario method...")
        scenario_result = terraform_gen.generate_infrastructure_scenario("red")
        
        print(f"Scenario result type: {type(scenario_result)}")
        if isinstance(scenario_result, dict):
            print(f"Scenario files: {list(scenario_result.keys())}")
            for filename, content in scenario_result.items():
                print(f"  {filename}: {len(content)} chars")
        
    except Exception as e:
        print(f"❌ Error testing TerraformGenerator: {e}")
        import traceback
        traceback.print_exc()

def test_kubernetes_generator():
    """Test KubernetesGenerator for comparison"""
    print("\n=== TESTING KubernetesGenerator FOR COMPARISON ===")
    
    try:
        # Initialize the generator
        vertex_client = VertexClient()
        k8s_gen = KubernetesGenerator(vertex_client)
        
        # Test the generate_infrastructure method
        print("1. Testing generate_infrastructure method...")
        theme = "Exposed Database on the Internet"
        result = k8s_gen.generate_infrastructure(theme)
        
        print(f"Result type: {type(result)}")
        print(f"Result length: {len(str(result))} characters")
        print(f"First 200 chars: {str(result)[:200]}")
        
        if "apiVersion" in str(result) or "kind:" in str(result):
            print("✅ KubernetesGenerator.generate_infrastructure() working!")
        else:
            print("❌ KubernetesGenerator.generate_infrastructure() not generating Kubernetes YAML")
            
    except Exception as e:
        print(f"❌ Error testing KubernetesGenerator: {e}")
        import traceback
        traceback.print_exc()

def test_app_generator_selection():
    """Test the app's generator selection logic"""
    print("\n=== TESTING APP GENERATOR SELECTION ===")
    
    try:
        # Import app functions
        from app import get_infrastructure_generator
        
        # Test Terraform selection
        terraform_gen = get_infrastructure_generator('terraform')
        print(f"Terraform generator type: {type(terraform_gen)}")
        print(f"Has generate_infrastructure: {hasattr(terraform_gen, 'generate_infrastructure')}")
        
        # Test Kubernetes selection
        k8s_gen = get_infrastructure_generator('kubernetes')
        print(f"Kubernetes generator type: {type(k8s_gen)}")
        print(f"Has generate_infrastructure: {hasattr(k8s_gen, 'generate_infrastructure')}")
        
        # Test calling the method
        if hasattr(terraform_gen, 'generate_infrastructure'):
            result = terraform_gen.generate_infrastructure("Test Theme")
            print(f"Terraform result type: {type(result)}, length: {len(str(result))}")
            print("✅ App generator selection working for Terraform!")
        else:
            print("❌ App generator missing generate_infrastructure method")
            
    except Exception as e:
        print(f"❌ Error testing app generator selection: {e}")
        import traceback
        traceback.print_exc()

def main():
    print("Testing Terraform generator directly...\n")
    
    test_terraform_generator()
    test_kubernetes_generator()
    test_app_generator_selection()

if __name__ == "__main__":
    main()
