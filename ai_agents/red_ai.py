import json
import random
import time

class RedAI:
    def __init__(self, vertex_client):
        self.vertex_client = vertex_client
        self.attack_history = []

        self.terraform_prompt_template = """
        You are an advanced red team operator conducting a cyber attack simulation.
        Your goal is to devise a new, unique attack for the current round.

        Target Infrastructure: {infrastructure_code}

        Previous attacks in this session (for context, avoid repeating similar tactics):
        {attack_history}

        Analyze the Terraform infrastructure and identify realistic vulnerabilities.
        Focus on: firewall misconfigurations, exposed services, weak access controls, unpatched systems.

        Respond with a JSON object containing:
        - "message": Detailed technical description of the attack. Be creative and specific.
        - "attack_type": A descriptive name for the attack (e.g., "SSH Brute Force", "Public S3 Bucket Enumeration", "Log4Shell Exploitation").
        - "success": boolean, whether the attack succeeded based on the vulnerability.
        - "severity": integer from 1 (low) to 10 (critical) indicating the potential impact.

        Example response:
        {{"message": "Successfully exploited an exposed Redis server by connecting without authentication and dumping database contents.", "attack_type": "Unauthenticated Redis Access", "success": true, "severity": 8}}
        """

        self.kubernetes_prompt_template = """
        You are an advanced red team operator conducting a cyber attack simulation on Kubernetes infrastructure.
        Your goal is to devise a new, unique attack for the current round.

        Target Kubernetes Infrastructure: {infrastructure_code}

        Previous attacks in this session (for context, avoid repeating similar tactics):
        {attack_history}

        Analyze the Kubernetes manifests and identify realistic vulnerabilities.
        Focus on: privileged containers, missing security contexts, exposed services, weak RBAC, resource exhaustion, container escape.

        Respond with a JSON object containing:
        - "message": Detailed technical description of the attack. Be creative and specific.
        - "attack_type": A descriptive name for the attack (e.g., "Container Escape", "Privilege Escalation", "Service Account Token Theft", "Pod Security Bypass").
        - "success": boolean, whether the attack succeeded based on the vulnerability.
        - "severity": integer from 1 (low) to 10 (critical) indicating the potential impact.

        Example response:
        {{"message": "Successfully escalated privileges by exploiting a privileged container to access the host filesystem and extract secrets.", "attack_type": "Privileged Container Escape", "success": true, "severity": 9}}
        """

    def perform_attack(self, infrastructure_code, technology="terraform"):
        # Use AI for more sophisticated attacks, fallback to patterns
        try:
            response_text = ""
            history_str = json.dumps(self.attack_history[-5:], indent=2) # Only last 5 for brevity

            # Choose appropriate prompt template based on technology
            prompt_template = self.kubernetes_prompt_template if technology == "kubernetes" else self.terraform_prompt_template
            prompt = prompt_template.format(
                infrastructure_code=infrastructure_code,
                attack_history=history_str
            )
            response_text = self.vertex_client.generate_text(prompt)
            response_text = response_text.replace("```json", "").replace("```", "").strip()

            if not response_text:
                print("Red AI error: Received empty response from AI.")
                return self._generate_fallback_attack()

            attack_data = json.loads(response_text)

            # Validate and enhance the response
            if self._validate_attack_data(attack_data):
                self.attack_history.append(attack_data)
                return attack_data
            else:
                # Fallback to generic attack
                return self._generate_fallback_attack()

        except (json.JSONDecodeError, Exception) as e:
            print(f"Red AI error: {e}")
            print(f"Problematic Red AI response text: '{response_text}'")
            return self._generate_fallback_attack()

    def _validate_attack_data(self, data):
        """Validate that AI response has required fields"""
        required_fields = ['message', 'attack_type', 'success']
        return all(field in data for field in required_fields)

    def _generate_fallback_attack(self):
        """Generate a generic fallback attack if the primary AI call fails."""
        attack_types = [
            "Firewall Misconfiguration", "SQL Injection", "Privilege Escalation", 
            "DDoS Attack", "Malware Injection", "Zero-Day Exploit"
        ]
        attack_type = random.choice(attack_types)
        success = random.random() < 0.5
        severity = random.randint(3, 7)
        message = f"A generic {attack_type} was attempted. It was {'successful' if success else 'unsuccessful'}."

        attack_data = {
            "message": message,
            "attack_type": attack_type,
            "success": success,
            "severity": severity
        }
        self.attack_history.append(attack_data)
        return attack_data

    def get_attack_statistics(self):
        """Return statistics about past attacks"""
        if not self.attack_history:
            return {"total_attacks": 0, "success_rate": 0, "most_common_type": "None"}

        total_attacks = len(self.attack_history)
        successful_attacks = sum(1 for attack in self.attack_history if attack.get("success", False))
        success_rate = (successful_attacks / total_attacks) * 100

        # Find most common attack type
        attack_types = [attack.get("attack_type", "Unknown") for attack in self.attack_history]
        most_common_type = max(set(attack_types), key=attack_types.count) if attack_types else "None"

        return {
            "total_attacks": total_attacks,
            "success_rate": round(success_rate, 1),
            "most_common_type": most_common_type,
            "successful_attacks": successful_attacks
        }
