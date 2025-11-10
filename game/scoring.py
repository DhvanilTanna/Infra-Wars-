class Scoring:
    # Attack type severity multipliers
    ATTACK_SEVERITY = {
        "Firewall Misconfiguration": 15,
        "SQL Injection": 20,
        "Cross-Site Scripting": 10,
        "Privilege Escalation": 25,
        "Data Breach": 30,
        "DDoS Attack": 12,
        "Malware Injection": 18,
        "Social Engineering": 8,
        "Zero-Day Exploit": 35,
        "Scanning": 2
    }

    # Defense action effectiveness
    DEFENSE_EFFECTIVENESS = {
        "Security Group Hardening": 15,
        "Patch Critical": 20,
        "Monitor Traffic": 8,
        "Firewall Lockdown": 25,
        "Incident Response": 12,
        "Vulnerability Scan": 5,
        "Access Control": 18,
        "Monitoring": 3
    }

    @staticmethod
    def calculate_health_impact(attack_result):
        """Calculate health impact based on attack type and success"""
        if not attack_result.get("success", False):
            return 2  # Small reward for blocking an attack

        attack_type = attack_result.get("attack_type", "Unknown")
        base_damage = Scoring.ATTACK_SEVERITY.get(attack_type, 10)

        # Add some randomness to make it more interesting
        import random
        variance = random.uniform(0.8, 1.2)
        final_damage = int(base_damage * variance)

        return -final_damage

    @staticmethod
    def calculate_defense_bonus(defense_result):
        """Calculate health bonus for successful defense actions"""
        if not defense_result.get("defense_action"):
            return 0

        defense_action = defense_result.get("defense_action", "Monitoring")
        base_bonus = Scoring.DEFENSE_EFFECTIVENESS.get(defense_action, 5)

        # Add some randomness
        import random
        variance = random.uniform(0.9, 1.1)
        final_bonus = int(base_bonus * variance)

        return final_bonus

    @staticmethod
    def calculate_threat_escalation(current_health):
        """Determine if threat level should escalate based on health"""
        if current_health < 30:
            return "CRITICAL"
        elif current_health < 50:
            return "HIGH"
        elif current_health < 70:
            return "MEDIUM"
        else:
            return "LOW"

    @staticmethod
    def get_attack_description(attack_type, success):
        """Get a descriptive message for the attack"""
        descriptions = {
            "Firewall Misconfiguration": {
                True: "Exploited open firewall rules to gain unauthorized access",
                False: "Attempted to exploit firewall but was blocked by security measures"
            },
            "SQL Injection": {
                True: "Successfully injected malicious SQL code into database queries",
                False: "SQL injection attempt detected and neutralized"
            },
            "Cross-Site Scripting": {
                True: "Injected malicious scripts into web application",
                False: "XSS attack attempt blocked by input validation"
            },
            "Privilege Escalation": {
                True: "Gained elevated system privileges through vulnerability exploitation",
                False: "Privilege escalation attempt detected and prevented"
            },
            "Data Breach": {
                True: "Successfully accessed and exfiltrated sensitive data",
                False: "Data access attempt blocked by access controls"
            },
            "DDoS Attack": {
                True: "Overwhelmed system resources with distributed attack",
                False: "DDoS attack mitigated by traffic filtering"
            },
            "Malware Injection": {
                True: "Successfully deployed malicious payload on target system",
                False: "Malware detected and quarantined by security systems"
            },
            "Social Engineering": {
                True: "Manipulated human factors to gain unauthorized access",
                False: "Social engineering attempt recognized and reported"
            },
            "Zero-Day Exploit": {
                True: "Exploited unknown vulnerability for system compromise",
                False: "Zero-day attempt detected by behavioral analysis"
            },
            "Scanning": {
                True: "Completed reconnaissance scan of target infrastructure",
                False: "Scanning activity detected and blocked"
            }
        }

        return descriptions.get(attack_type, {
            True: f"Successfully executed {attack_type} attack",
            False: f"{attack_type} attack was prevented"
        })[success]

    @staticmethod
    def get_defense_description(defense_action):
        """Get a descriptive message for the defense action"""
        descriptions = {
            "Security Group Hardening": "Tightened security group rules and access controls",
            "Patch Critical": "Applied critical security patches to vulnerable systems",
            "Monitor Traffic": "Enhanced network traffic monitoring and analysis",
            "Firewall Lockdown": "Implemented strict firewall rules and port restrictions",
            "Incident Response": "Activated incident response procedures and containment",
            "Vulnerability Scan": "Performed comprehensive vulnerability assessment",
            "Access Control": "Strengthened user access controls and authentication",
            "Monitoring": "Increased system monitoring and alerting capabilities"
        }

        return descriptions.get(defense_action, f"Executed {defense_action} defensive measure")
