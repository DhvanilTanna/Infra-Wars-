import time

class ChaosAI:
    def __init__(self, vertex_client):
        self.vertex_client = vertex_client
        self.prompt_template = """
You are a cloud security expert creating educational scenarios.
Your task is to generate a vulnerable Terraform configuration for Google Cloud Platform (GCP) based on a given theme.
The code should be a single, valid HCL block. Do not add any explanations or markdown formatting like ```hcl.

Theme: "{theme}"

Based on this theme, create a realistic but simple Terraform configuration that clearly demonstrates the security risk.
For example, if the theme is "Exposed Database on the Internet", create a 'google_sql_database_instance' with a public IP and a 'google_compute_firewall' rule allowing traffic from '0.0.0.0/0' on port 3306.
If the theme is "Overly Permissive IAM Roles", create a 'google_service_account' and bind it to a project-level 'roles/editor' or 'roles/owner' role.

Generate only the Terraform code. Do not add any explanations or markdown formatting like ```hcl.
        """

    def generate_infrastructure(self, theme: str):
        prompt = self.prompt_template.format(theme=theme)
        response_text = self.vertex_client.generate_text(prompt)
        
        # Basic error handling and validation
        if "Error" in response_text or "resource" not in response_text.lower():
            print(f"Error generating Terraform code for theme '{theme}': {response_text}")
            return f"""
# Fallback infrastructure for theme: {theme}
# AI generation failed.
resource "google_compute_instance" "fallback_instance" {{
  name         = "fallback-for-{theme.lower().replace(' ', '-')}"
  machine_type = "f1-micro"
  zone         = "us-central1-a"

  boot_disk {{
    initialize_params {{
      image = "debian-cloud/debian-11"
    }}
  }}

  network_interface {{
    network = "default"
  }}
}}
"""
        # Clean up potential markdown formatting from the LLM response
        if "```hcl" in response_text:
            response_text = response_text.split("```hcl")[1].strip()
        if "```" in response_text:
            response_text = response_text.replace("```", "").strip()

        return response_text
