import json
import random

class BlueAI:
    def __init__(self, vertex_client):
        self.vertex_client = vertex_client
        self.defense_history = []

        self.terraform_prompt_template = """
        You are an elite cybersecurity defender responding to a cyber attack.
        Your goal is to devise a new, effective defense for the current round.

        Your Infrastructure:
        {infrastructure_code}

        Attack Details:
        {attack_event}

        Your previous defense actions (for context, try different strategies):
        {defense_history}

        Analyze the attack and provide an appropriate defense response.
        If possible, provide hardened Terraform code to fix the vulnerability.

        Respond with JSON containing:
        - "message": Detailed technical description of the defensive action taken.
        - "defense_action": A descriptive name for the defense (e.g., "Implement Egress Filtering", "Patch Log4j Vulnerability", "Rotate Compromised Keys").
        - "terraform_code": Updated, hardened Terraform code. If no code change is applicable, return the original code with comments explaining the ideal fix.
        - "effectiveness": integer from 1 (low) to 10 (high) indicating how effective this defense is against the described attack.

        Example response:
        {{"message": "Applied a new firewall rule to restrict ingress traffic on port 6379 to the internal VPC network only.", "defense_action": "Restrict Redis Port Access", "terraform_code": "resource \\"google_compute_firewall\\" \\"restricted-redis\\" {{ ... }}", "effectiveness": 9}}
        """

        self.kubernetes_prompt_template = """
        You are an elite cybersecurity defender responding to a cyber attack on Kubernetes infrastructure.
        Your goal is to devise a new, effective defense for the current round.

        Your Kubernetes Infrastructure:
        {infrastructure_code}

        Attack Details:
        {attack_event}

        Your previous defense actions (for context, try different strategies):
        {defense_history}

        Analyze the attack and provide an appropriate defense response.
        If possible, provide hardened Kubernetes YAML to fix the vulnerability.

        Respond with JSON containing:
        - "message": Detailed technical description of the defensive action taken.
        - "defense_action": A descriptive name for the defense (e.g., "Implement Pod Security Policy", "Add Security Context", "Apply Network Policy").
        - "kubernetes_code": Updated, hardened Kubernetes YAML. If no code change is applicable, return the original code with comments explaining the ideal fix.
        - "effectiveness": integer from 1 (low) to 10 (high) indicating how effective this defense is against the described attack.

        Example response:
        {{"message": "Applied a security context to prevent privileged container execution and added resource limits to prevent resource exhaustion.", "defense_action": "Harden Pod Security", "kubernetes_code": "apiVersion: v1\\nkind: Pod\\nspec:\\n  securityContext:\\n    runAsNonRoot: true\\n    runAsUser: 1000", "effectiveness": 8}}
        """

        self.propose_options_terraform_prompt = """
        You are a senior cybersecurity analyst AI. Your task is to analyze a vulnerable Terraform infrastructure, a recent attack, and an intelligence report from your commander, then propose three distinct, actionable defense options.

        Vulnerable Infrastructure:
        {infrastructure_code}

        Ground Truth Attack Details (for your context only):
        {attack_event}

        Intelligence Report from your team:
        {intel_report}

        For each of the three options, provide a JSON object with the following keys:
        - "name": A short, clear title for the defense (e.g., "Isolate Database", "Apply Rate Limiting").
        - "description": A concise explanation of what the action entails.
        - "pros": A brief list of advantages (e.g., "Quick fix", "Permanent solution").
        - "cons": A brief list of disadvantages (e.g., "May cause downtime", "High resource cost").
        - "effectiveness": Your estimated effectiveness against this specific attack (integer 1-10).
        - "cost": An estimated resource cost for this action (integer 1-10).

        Return a single JSON object with a key "options" containing a list of these three JSON objects. Be creative and offer a range of solutions, from quick patches to comprehensive hardening. If the intel is vague, the options should be more general. If the intel is specific, provide targeted solutions.
        """

        self.propose_options_kubernetes_prompt = """
        You are a senior cybersecurity analyst AI. Your task is to analyze a vulnerable Kubernetes infrastructure, a recent attack, and an intelligence report from your commander, then propose three distinct, actionable defense options.

        Vulnerable Kubernetes Infrastructure:
        {infrastructure_code}

        Ground Truth Attack Details (for your context only):
        {attack_event}

        Intelligence Report from your team:
        {intel_report}

        For each of the three options, provide a JSON object with the following keys:
        - "name": A short, clear title for the defense (e.g., "Apply Pod Security Standards", "Implement Network Policy").
        - "description": A concise explanation of what the Kubernetes action entails.
        - "pros": A brief list of advantages (e.g., "Kubernetes native", "Prevents privilege escalation").
        - "cons": A brief list of disadvantages (e.g., "May break legacy apps", "Requires RBAC changes").
        - "effectiveness": Your estimated effectiveness against this specific attack (integer 1-10).
        - "cost": An estimated resource cost for this action (integer 1-10).

        Return a single JSON object with a key "options" containing a list of these three JSON objects. Focus on Kubernetes-specific security measures like Pod Security Standards, Network Policies, RBAC, Security Contexts, Resource Quotas, etc. Be creative and offer a range of solutions, from quick patches to comprehensive hardening.
        """

        self.implement_defense_prompt = """
        You are an elite cybersecurity defender AI. Your commander has chosen a defense strategy. Your task is to implement it and provide a debrief.

        Your Infrastructure:
        {terraform_code}

        Ground Truth Attack Details (for your context only):
        {attack_event}

        Commander's Chosen Defense:
        {chosen_option_json}

        Your Team's Intelligence Report that led to this choice:
        {intel_report}

        Follow these steps:
        1. Generate the hardened Terraform code that implements the chosen defense.
        2. Create a "Commander's Debrief": A short, educational paragraph. Explain the security principle behind the chosen action (e.g., "Principle of Least Privilege", "Defense in Depth"). Critically evaluate the choice: explain why it was effective or ineffective based on how the commander's intel aligned with the ground truth of the attack.
        3. Generate a final JSON response with the keys "message", "defense_action", "terraform_code", "effectiveness", and "debrief".
        """

    def defend(self, infrastructure_code, attack_event, command=None, technology="terraform"):
        try:
            # If command is provided, use it directly
            response_text = ""
            if command:
                return self.implement_choice(infrastructure_code, attack_event, command, "No intel report available for this mode.", technology)

            # Use AI for sophisticated defense, fallback to patterns
            history_str = json.dumps(self.defense_history[-5:], indent=2)

            # Choose appropriate prompt template based on technology
            prompt_template = self.kubernetes_prompt_template if technology == "kubernetes" else self.terraform_prompt_template
            prompt = prompt_template.format(
                infrastructure_code=infrastructure_code,
                attack_event=json.dumps(attack_event),
                defense_history=history_str
            )
            response_text = self.vertex_client.generate_text(prompt)
            response_text = response_text.replace("```json", "").replace("```", "").strip()

            if not response_text:
                print("Blue AI error: Received empty response from AI.")
                return self._generate_fallback_defense(attack_event, infrastructure_code, technology)

            defense_data = json.loads(response_text)

            if self._validate_defense_data(defense_data):
                # Ensure infrastructure code is present, even if it's the original
                code_key = 'kubernetes_code' if technology == 'kubernetes' else 'terraform_code'
                if code_key not in defense_data:
                    defense_data[code_key] = infrastructure_code
                self.defense_history.append(defense_data)
                return defense_data
            else:
                return self._generate_fallback_defense(attack_event, infrastructure_code, technology)

        except (json.JSONDecodeError, Exception) as e:
            print(f"Blue AI error: {e}")
            print(f"Problematic Blue AI response text: '{response_text}'")
            return self._generate_fallback_defense(attack_event, infrastructure_code, technology)

    def generate_defense_from_hypothesis(self, terraform_code, attack_event, hypothesis):
        """Generates a defense and debrief based on the player's hypothesis."""
        response_text = ""
        # This prompt is a bit different, it's a one-shot implementation
        # based on the player's direct input, not pre-canned options.
        implement_prompt = """
        You are an elite cybersecurity defender AI. Your commander has submitted a threat hypothesis. Your task is to act on it and provide a debrief.

        Your Infrastructure:
        {terraform_code}

        Ground Truth Attack Details (for your context only, DO NOT reveal this in your response):
        {attack_event}

        Commander's Threat Hypothesis:
        {hypothesis_json}

        Follow these steps:
        1. Based *only* on the Commander's Hypothesis, generate hardened Terraform code to mitigate the described threat.
        2. Create a "Commander's Debrief": A short, educational paragraph. Explain the security principle behind the action you took. Critically evaluate the commander's hypothesis against the ground truth: explain why the action was effective or ineffective.
        3. Generate a final JSON response with the keys "message", "defense_action", "terraform_code", "effectiveness", and "debrief".
        """
        try:
            prompt = implement_prompt.format(
                terraform_code=terraform_code,
                attack_event=json.dumps(attack_event),
                hypothesis_json=json.dumps(hypothesis)
            )
            return self._get_ai_defense_response(prompt, terraform_code, attack_event)
        except Exception as e:
            print(f"Blue AI error (generate_defense_from_hypothesis): {e}")
            return self._generate_fallback_defense(attack_event, terraform_code)

    def propose_options(self, infrastructure_code, attack_event, intel_report, technology="terraform"):
        """Proposes a set of defense options to the player."""
        try:
            # Choose appropriate prompt template based on technology
            prompt_template = self.propose_options_kubernetes_prompt if technology == "kubernetes" else self.propose_options_terraform_prompt
            prompt = prompt_template.format(
                infrastructure_code=infrastructure_code,
                attack_event=json.dumps(attack_event),
                intel_report=intel_report
            )
            response_text = self.vertex_client.generate_text(prompt)
            response_text = response_text.replace("```json", "").replace("```", "").strip()
            if not response_text:
                raise ValueError("Received empty response from AI.")
            data = json.loads(response_text)
            return data.get("options", [])
        except (json.JSONDecodeError, ValueError, Exception) as e:
            print(f"Blue AI error (propose_options): {e}")
            # Return technology-specific fallback options
            return self._get_fallback_options(technology)

    def _get_fallback_options(self, technology="terraform"):
        """Get technology-specific fallback options."""
        if technology == "kubernetes":
            return [
                {"name": "Fallback: Pod Security Standards", "description": "Apply restricted security context to pods.", "pros": ["Kubernetes native"], "cons": ["May break apps"], "effectiveness": 6, "cost": 4},
                {"name": "Fallback: Network Policy", "description": "Implement network segmentation.", "pros": ["Isolates workloads"], "cons": ["Complex setup"], "effectiveness": 7, "cost": 5},
                {"name": "Fallback: RBAC Hardening", "description": "Restrict service account permissions.", "pros": ["Principle of least privilege"], "cons": ["May break automation"], "effectiveness": 5, "cost": 3},
            ]
        else:
            return [
                {"name": "Fallback: Firewall Lockdown", "description": "Apply strict firewall rules.", "pros": ["Simple"], "cons": ["Might break things"], "effectiveness": 6, "cost": 5},
                {"name": "Fallback: Monitor Traffic", "description": "Increase monitoring and logging.", "pros": ["Safe"], "cons": ["Passive"], "effectiveness": 3, "cost": 2},
                {"name": "Fallback: Patch System", "description": "Apply a generic security patch.", "pros": ["Might fix it"], "cons": ["Unspecific"], "effectiveness": 5, "cost": 7},
            ]

    def implement_choice(self, terraform_code, attack_event, chosen_option, intel_report):
        """Implements the player's chosen defense option."""
        try:
            prompt = self.implement_defense_prompt.format(
                terraform_code=terraform_code,
                attack_event=json.dumps(attack_event),
                chosen_option_json=json.dumps(chosen_option),
                intel_report=intel_report
            )
            return self._get_ai_defense_response(prompt, terraform_code, attack_event)
        except Exception as e:
            print(f"Blue AI error (implement_choice): {e}")
            return self._generate_fallback_defense(attack_event, terraform_code)

    def _get_ai_defense_response(self, prompt, terraform_code, attack_event):
        response_text = self.vertex_client.generate_text(prompt)
        response_text = response_text.replace("```json", "").replace("```", "").strip()
        if not response_text:
            raise ValueError("Received empty response from AI.")
        try:
            defense_data = json.loads(response_text)
            if self._validate_defense_data(defense_data):
                if 'terraform_code' not in defense_data:
                    defense_data['terraform_code'] = terraform_code
                self.defense_history.append(defense_data)
                return defense_data
            else:
                raise ValueError("AI response missing required fields.")
        except (json.JSONDecodeError, ValueError, Exception) as e:
            print(f"Blue AI error (_get_ai_defense_response): {e}")
            print(f"Problematic Blue AI response text: '{response_text}'")
            return self._generate_fallback_defense(attack_event, terraform_code)

    def _validate_defense_data(self, data):
        """Validate that AI response has required fields"""
        required_fields = ['message', 'defense_action']
        return all(field in data for field in required_fields)

    def _generate_fallback_defense(self, attack_event, infrastructure_code, technology="terraform"):
        """Generate a generic fallback defense if the primary AI call fails."""
        defense_actions = [
            "Security Group Hardening", "Firewall Lockdown", "Patch Critical",
            "Monitor Traffic", "Access Control", "Incident Response", "Vulnerability Scan"
        ]
        defense_action = random.choice(defense_actions)
        message = f"A generic '{defense_action}' protocol was initiated in response to the attack."
        effectiveness = random.randint(4, 7)

        # Fallback should NOT modify code, just return the original.
        code_key = 'kubernetes_code' if technology == 'kubernetes' else 'terraform_code'
        defense_data = {
            "message": message,
            "defense_action": defense_action,
            code_key: infrastructure_code,
            "effectiveness": effectiveness
        }
        self.defense_history.append(defense_data)
        return defense_data

    def get_defense_statistics(self):
        """Return statistics about past defenses"""
        if not self.defense_history:
            return {"total_defenses": 0, "avg_effectiveness": 0, "most_used_action": "None"}

        total_defenses = len(self.defense_history)
        effectiveness_scores = [d.get("effectiveness", 5) for d in self.defense_history]
        avg_effectiveness = sum(effectiveness_scores) / len(effectiveness_scores)

        # Find most used defense action
        actions = [d.get("defense_action", "Unknown") for d in self.defense_history]
        most_used_action = max(set(actions), key=actions.count) if actions else "None"

        return {
            "total_defenses": total_defenses,
            "avg_effectiveness": round(avg_effectiveness, 1),
            "most_used_action": most_used_action
        }
