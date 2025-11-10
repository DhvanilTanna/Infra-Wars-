import random
from typing import List, Dict, Any

class AIEduGame:
    def __init__(self, ai1, ai2, infrastructure_generator, max_rounds=8, technology='terraform'):
        self.ai1 = ai1  # Blue AI (defender)
        self.ai2 = ai2  # Red AI (attacker)
        self.infrastructure_generator = infrastructure_generator  # Technology-specific generator
        self.technology = technology  # 'terraform' or 'kubernetes'
        self.max_rounds = min(max_rounds, 10)
        self.current_round = 0
        self.state = self._init_state()
        self.history = []  # Stores round-by-round actions and explanations
        self.effectiveness_matrix = {
            'Security Group Hardening': {
                'Firewall Misconfiguration': 1.5,
                'Privilege Escalation': 1.2,
                'default': 0.8
            },
            'Firewall Lockdown': {
                'DDoS Attack': 1.8,
                'Firewall Misconfiguration': 1.5,
                'default': 1.0
            },
            'Patch Critical': {
                'Zero-Day Exploit': 1.5,
                'SQL Injection': 1.3,
                'Malware Injection': 1.2,
                'default': 0.9
            },
            'Monitor Traffic': {
                'DDoS Attack': 1.2,
                'Data Exfiltration': 1.2,
                'default': 1.0
            },
            'Access Control': {
                'Privilege Escalation': 1.8,
                'Credential Theft': 1.5,
                'SQL Injection': 1.1,
                'default': 1.0
            },
            'Incident Response': {
                'Zero-Day Exploit': 1.2,
                'Malware Injection': 1.2,
                'default': 1.0
            },
            'Vulnerability Scan': {'default': 0.7}
        }

    def _init_state(self) -> Dict[str, Any]:
        # Each round will have different infrastructure scenarios (technology-agnostic)
        self.scenario_themes = [
            "Exposed Database on the Internet",
            "Public Storage Bucket with Sensitive Data",
            "Vulnerable Container Registry with Public Images",
            "Unauthenticated API Gateway",
            "Misconfigured Load Balancer allowing Backend Exposure",
            "Overly Permissive IAM Roles for Public Services",
            "Insecure Network Firewall with 'allow all' rules",
            "Web Application with a known RCE vulnerability",
            "Leaked Service Account Keys with High Privileges",
            "Server-Side Request Forgery (SSRF) in a Metadata Service"
        ]
        
        return {
            'blue_score': 0,
            'red_score': 0,
            'infrastructure': "# Infrastructure will be generated in the first round.",
            'system_health': 100,
            'vulnerabilities_found': 0,
            'defenses_deployed': 0,
            'round': 0,
            'current_scenario': 0
        }

    def _apply_defense_to_infrastructure(self, original_infrastructure: str, defense: Dict) -> str:
        """Apply defense changes to infrastructure code"""
        # If the defense action provided new infrastructure code, use it.
        # Otherwise, return the original code.
        if self.technology == 'kubernetes':
            return defense.get('kubernetes_code', defense.get('infrastructure_code', original_infrastructure))
        else:
            return defense.get('terraform_code', defense.get('infrastructure_code', original_infrastructure))
    
    def _generate_learning_points(self, scenario: Dict, red_attack: Dict, blue_defense: Dict) -> Dict[str, str]:
        """Generate educational learning points for the round"""
        attack_concept = f"{red_attack.get('attack_type', 'N/A')}: {red_attack.get('message', 'No description available.')}"
        defense_concept = f"{blue_defense.get('defense_action', 'N/A')}: {blue_defense.get('message', 'No description available.')}"
        
        security_lesson = "Always implement defense-in-depth with multiple security layers. Regular security assessments and monitoring are essential for cloud infrastructure."
        
        real_world_context = f"This scenario, '{scenario['name']}', highlights common misconfigurations. "
        
        # Add scenario-specific learning points
        if 'Database' in scenario['name']:
            real_world_context += "Never expose databases to the internet. Use private subnets and proper authentication."
        elif 'Storage' in scenario['name']:
            real_world_context += "Always configure storage buckets with proper access controls and encryption."
        elif 'Container' in scenario['name']:
            real_world_context += "Implement image scanning, runtime protection, and proper RBAC for containers."
        elif 'API' in scenario['name']:
            real_world_context += "Use authentication, rate limiting, and input validation for all APIs."
        elif 'Load Balancer' in scenario['name']:
            real_world_context += "Configure SSL termination, health checks, and proper backend security."
        elif 'IAM' in scenario['name']:
            real_world_context += "Follow the principle of least privilege and regularly audit permissions."
        elif 'Network' in scenario['name']:
            real_world_context += "Implement proper network segmentation and firewall rules."
        elif 'Application' in scenario['name']:
            real_world_context += "Keep applications updated, use secure coding practices, and implement proper authentication."
        
        return {
            'attack_concept': attack_concept,
            'defense_concept': defense_concept,
            'security_lesson': security_lesson,
            'real_world_context': real_world_context
        }

    def play_round(self):
        if self.current_round >= self.max_rounds:
            return None  # Game over

        theme = self.scenario_themes[self.current_round]
        # Create a scenario object for use in learning points and other logic
        scenario = {'name': theme}

        # Dynamically generate infrastructure for the current round's scenario
        if self.technology == 'kubernetes':
            # Generate Kubernetes manifests using the themed generator
            infra_code = self.infrastructure_generator.generate_infrastructure(theme)
        else:
            # Generate Terraform code
            infra_code = self.infrastructure_generator.generate_infrastructure(theme)

        self.state['infrastructure'] = infra_code
        # Add generated code to scenario dict for use in this round
        scenario['infrastructure'] = infra_code

        self.current_round += 1
        self.state['round'] = self.current_round

        # Capture infrastructure before the round
        infrastructure_before = self.state['infrastructure']

        # Red AI performs an attack
        attack_result = self.ai2.perform_attack(infrastructure_before, technology=self.technology)

        # Blue AI responds with defense
        defense_result = self.ai1.defend(infrastructure_before, attack_result, technology=self.technology)

        # Resolve the round
        round_result = self._resolve_round(attack_result, defense_result)

        # Generate the 'after' state of the infrastructure based on the defense
        infrastructure_after = self._apply_defense_to_infrastructure(infrastructure_before, defense_result)

        # Store round history with educational content
        round_summary = {
            'round': self.current_round,
            'infrastructure_before': infrastructure_before,
            'attack': attack_result,
            'defense': defense_result,
            'result': round_result,
            'infrastructure_after': infrastructure_after,
            'system_health': self.state['system_health'],
            'blue_score': self.state['blue_score'],
            'red_score': self.state['red_score'],
            'learning_points': self._generate_learning_points(scenario, attack_result, defense_result),
            'vulnerabilities_found': self.state['vulnerabilities_found'],
            'defenses_deployed': self.state['defenses_deployed'],
        }
        self.history.append(round_summary)
        return round_summary

    def _resolve_round(self, attack_result, defense_result):
        """Resolve the attack and defense, update scores and infrastructure"""
        base_attack_success = attack_result.get('success', False)
        attack_severity = attack_result.get('severity', 5)
        attack_type = attack_result.get('attack_type', 'Unknown')

        base_defense_effectiveness = defense_result.get('effectiveness', 5)
        defense_action = defense_result.get('defense_action', 'None')

        # Calculate nuanced defense effectiveness based on attack/defense pairing
        defense_matrix = self.effectiveness_matrix.get(defense_action, {})
        multiplier = defense_matrix.get(attack_type, defense_matrix.get("default", 1.0))
        final_defense_effectiveness = int(base_defense_effectiveness * multiplier * random.uniform(0.9, 1.1))
        final_defense_effectiveness = max(1, min(10, final_defense_effectiveness))

        # An effective defense can thwart a "successful" attack
        attack_success = base_attack_success
        if base_attack_success and final_defense_effectiveness >= attack_severity:
            # Add a base chance to block even if severities are matched
            block_chance = 0.2 + ((final_defense_effectiveness - attack_severity) / 10.0)
            if random.random() < block_chance:
                attack_success = False

        health_damage = 0
        defense_bonus = 0
        red_points_this_round = 0
        blue_points_this_round = 0

        if attack_success:
            # Attack succeeded, but defense can mitigate damage
            health_damage = max(1, (attack_severity * 2) - final_defense_effectiveness)
            self.state['system_health'] -= health_damage
            red_points_this_round = attack_severity
            # Blue team gets points for mitigation effort
            blue_points_this_round = final_defense_effectiveness // 2
            self.state['vulnerabilities_found'] += 1
        else:
            # Attack failed/was blocked
            health_damage = 0
            red_points_this_round = 1
            # Blue team gets full points for a successful block
            blue_points_this_round = final_defense_effectiveness

        # Defense always provides some health bonus and points for deployment
        defense_bonus = final_defense_effectiveness // 2
        self.state['system_health'] += defense_bonus
        blue_points_this_round += defense_bonus
        self.state['defenses_deployed'] += 1

        self.state['red_score'] += red_points_this_round
        self.state['blue_score'] += blue_points_this_round
        self.state['system_health'] = max(0, min(100, self.state['system_health']))

        round_winner = "Draw"
        if red_points_this_round > blue_points_this_round:
            round_winner = "Red Team"
        elif blue_points_this_round > red_points_this_round:
            round_winner = "Blue Team"

        return {
            'health_damage': health_damage,
            'defense_bonus': defense_bonus,
            'attack_success': attack_success,
            'defense_action': defense_result.get('defense_action', 'None'),
            'round_winner': round_winner
        }

    def is_over(self):
        return self.current_round >= self.max_rounds or self.state['system_health'] <= 0

    def get_winner(self):
        if self.state['system_health'] <= 0:
            return 'Red AI (System Compromised)'
        elif self.state['blue_score'] > self.state['red_score']:
            return 'Blue AI (Defender Wins)'
        elif self.state['red_score'] > self.state['blue_score']:
            return 'Red AI (Attacker Wins)'
        else:
            return 'Draw'

    def get_history(self) -> List[Dict[str, Any]]:
        return self.history 