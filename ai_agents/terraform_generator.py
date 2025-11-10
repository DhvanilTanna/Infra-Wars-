import random
import json
from typing import Dict, List, Tuple
from .vulnerability_vector_store import VulnerabilityVectorStore, VulnerabilityEntry
from datetime import datetime

class TerraformGenerator:
    def __init__(self, vertex_client):
        self.vertex_client = vertex_client
        self.vector_store = VulnerabilityVectorStore()
        self.vector_store.load_store()  # Load existing vulnerabilities
        self.infrastructure_types = [
            "web_application", "microservices", "data_pipeline", 
            "ml_platform", "e_commerce", "financial_system"
        ]
        self.vulnerability_categories = [
            "network_security", "access_control", "data_protection",
            "compute_security", "storage_security", "monitoring_gaps"
        ]

    def generate_infrastructure(self, theme: str = None) -> str:
        """Generate Terraform infrastructure based on a theme (for AI vs AI compatibility)"""
        if theme:
            # Generate themed Terraform code using AI
            return self._generate_themed_terraform_code(theme)
        else:
            # Default generation - return first file from scenario
            files = self.generate_infrastructure_scenario("default")
            return files.get('main.tf', list(files.values())[0] if files else '')

    def _generate_themed_terraform_code(self, theme: str) -> str:
        """Generate Terraform code based on a specific security theme using AI"""
        prompt = f"""
        Generate a realistic GCP Terraform configuration that demonstrates the security vulnerability: "{theme}"

        Requirements:
        1. Create a focused, educational example that clearly shows the security issue
        2. Use proper Terraform syntax and GCP resources
        3. Include comments explaining the vulnerability
        4. Make it realistic but simple enough for learning
        5. Focus on the specific security theme provided

        Theme: {theme}

        Examples:
        - For "Exposed Database": Create google_sql_database_instance with public IP and open firewall
        - For "Weak IAM": Create overly permissive service account bindings
        - For "Unencrypted Storage": Create storage bucket without encryption
        - For "Network Security": Create VPC with overly permissive firewall rules

        Return only the Terraform code, no explanations or markdown formatting.
        """

        try:
            response = self.vertex_client.generate_text(prompt)
            # Clean up potential markdown formatting
            if "```hcl" in response:
                response = response.split("```hcl")[1].strip()
            if "```" in response:
                response = response.replace("```", "").strip()
            return response
        except Exception as e:
            print(f"Error generating themed Terraform: {e}")
            return self._get_fallback_terraform_code(theme)

    def _get_fallback_terraform_code(self, theme: str) -> str:
        """Fallback Terraform code when AI generation fails"""
        theme_safe = theme.lower().replace(' ', '-').replace('_', '-')
        return f'''# Terraform configuration for theme: {theme}
terraform {{
  required_providers {{
    google = {{
      source  = "hashicorp/google"
      version = "~> 4.0"
    }}
  }}
}}

# VULNERABILITY: Demonstrates {theme}
resource "google_compute_instance" "vulnerable_instance" {{
  name         = "vulnerable-{theme_safe}"
  machine_type = "f1-micro"
  zone         = "us-central1-a"

  boot_disk {{
    initialize_params {{
      image = "debian-cloud/debian-11"
    }}
  }}

  network_interface {{
    network = "default"
    # VULNERABILITY: Public IP without proper access controls
    access_config {{}}
  }}

  # VULNERABILITY: Overly permissive metadata
  metadata = {{
    enable-oslogin = "false"
  }}

  tags = ["vulnerable", "demo"]
}}

# VULNERABILITY: Overly permissive firewall rule
resource "google_compute_firewall" "allow_all" {{
  name    = "allow-all-{theme_safe}"
  network = "default"

  allow {{
    protocol = "tcp"
    ports    = ["0-65535"]
  }}

  source_ranges = ["0.0.0.0/0"]
  target_tags   = ["vulnerable"]
}}'''

    def generate_infrastructure_scenario(self, team: str) -> Dict[str, str]:
        """Generate a complete infrastructure scenario with vulnerabilities"""
        scenario_type = random.choice(self.infrastructure_types)
        
        prompt = f"""
        Generate a realistic GCP Terraform infrastructure scenario for a {scenario_type} system.
        This is for Team {team.upper()} in a cybersecurity training exercise.
        
        Requirements:
        1. Create a complete, realistic infrastructure with 15-20 resources
        2. Include multiple resource types: VPC, subnets, compute instances, databases, storage, load balancers, IAM
        3. Embed exactly 12 realistic security vulnerabilities across different categories
        4. Make it educational - vulnerabilities should be subtle but realistic
        5. Include proper Terraform structure with variables, outputs, and modules
        
        Infrastructure scenario: {scenario_type}
        Team: {team}
        
        Generate 6 separate Terraform files:
        1. main.tf - Main infrastructure resources
        2. variables.tf - Input variables with validation
        3. outputs.tf - Resource outputs
        4. network.tf - VPC and networking components  
        5. security.tf - IAM roles and security policies
        6. monitoring.tf - Logging and monitoring setup
        
        Each file should be production-ready but contain 2 vulnerabilities.
        Mark vulnerabilities with comments like "# VULNERABILITY X: description"
        
        Return as JSON with file names as keys and content as values.
        """
        
        try:
            response = self.vertex_client.generate_text(prompt)
            # Parse the AI response and extract file contents
            return self._parse_terraform_response(response, team, scenario_type)
        except Exception as e:
            print(f"Error generating Terraform: {e}")
            return self._fallback_infrastructure(team)

    def generate_vulnerability_hints(self, file_content: str, team: str) -> List[str]:
        """Generate AI-powered hints for vulnerabilities in the code"""
        prompt = f"""
        Analyze this Terraform code and provide 3 educational hints about potential security vulnerabilities.
        Make hints educational but not too obvious - this is for Team {team.upper()} cybersecurity training.
        
        Terraform code:
        {file_content[:2000]}...
        
        Provide hints in this format:
        1. [Category] - Brief hint about what to look for
        2. [Category] - Another security concern to investigate  
        3. [Category] - Third area that needs attention
        
        Focus on realistic security issues like:
        - Network access controls
        - IAM permissions
        - Data encryption
        - Resource exposure
        - Logging gaps
        """
        
        try:
            response = self.vertex_client.generate_text(prompt)
            return self._parse_hints(response)
        except Exception as e:
            print(f"Error generating hints: {e}")
            return ["Check network security configurations", "Review IAM permissions", "Verify encryption settings"]

    def validate_fix_suggestion(self, original_code: str, suggested_fix: str, team: str) -> Dict:
        """AI-powered validation of security fix suggestions"""
        prompt = f"""
        Evaluate this security fix suggestion for Team {team.upper()}.
        
        Original code:
        {original_code[:1000]}
        
        Suggested fix:
        {suggested_fix}
        
        Analyze if this fix:
        1. Actually addresses a real security vulnerability
        2. Follows security best practices
        3. Doesn't break functionality
        4. Is properly implemented
        
        Return JSON with:
        {
            "is_valid": true/false,
            "score": 1-10,
            "feedback": "detailed explanation",
            "vulnerability_type": "category of vulnerability fixed",
            "improvement_suggestions": ["suggestion1", "suggestion2"]
        }
        """
        
        try:
            response = self.vertex_client.generate_text(prompt)
            return self._parse_validation_response(response)
        except Exception as e:
            print(f"Error validating fix: {e}")
            return {
                "is_valid": True,
                "score": 5,
                "feedback": "Fix suggestion received",
                "vulnerability_type": "general",
                "improvement_suggestions": []
            }

    def _parse_terraform_response(self, response: str, team: str, scenario: str) -> Dict[str, str]:
        """Parse AI response and extract Terraform files"""
        try:
            # Try to extract JSON from response
            if '{' in response and '}' in response:
                start = response.find('{')
                end = response.rfind('}') + 1
                json_str = response[start:end]
                return json.loads(json_str)
        except:
            pass
        
        # Fallback: generate structured files
        return self._generate_structured_files(team, scenario)

    def _generate_structured_files(self, team: str, scenario: str) -> Dict[str, str]:
        """Generate structured Terraform files when AI parsing fails"""
        files = {}
        
        # Generate each file with AI
        file_prompts = {
            'main.tf': f"Generate main.tf for {scenario} infrastructure for team {team} with 4 vulnerabilities",
            'variables.tf': f"Generate variables.tf with input validation for team {team} infrastructure",
            'outputs.tf': f"Generate outputs.tf for {scenario} infrastructure outputs",
            'network.tf': f"Generate network.tf with VPC and networking for team {team} with 2 network vulnerabilities",
            'security.tf': f"Generate security.tf with IAM and security policies with 3 access control vulnerabilities", 
            'monitoring.tf': f"Generate monitoring.tf with logging setup with 3 monitoring gaps"
        }
        
        for filename, prompt in file_prompts.items():
            try:
                content = self.vertex_client.generate_text(f"""
                Create a realistic Terraform file: {filename}
                {prompt}
                
                Requirements:
                - Production-ready syntax
                - Include comments explaining resources
                - Embed realistic security vulnerabilities marked with # VULNERABILITY X: description
                - Use proper Terraform best practices
                - Make it educational for cybersecurity training
                
                Return only the Terraform code, no explanations.
                """)
                files[filename] = content
            except Exception as e:
                print(f"Error generating {filename}: {e}")
                files[filename] = self._fallback_file_content(filename, team)
        
        return files

    def _fallback_infrastructure(self, team: str) -> Dict[str, str]:
        """Fallback infrastructure when AI generation fails"""
        return {
            'main.tf': f'''# {team.upper()} Team Infrastructure
terraform {{
  required_providers {{
    google = {{
      source  = "hashicorp/google"
      version = "~> 4.0"
    }}
  }}
}}

# VULNERABILITY 1: Missing project validation
variable "project_id" {{
  description = "GCP Project ID"
  type        = string
}}

# Basic VPC
resource "google_compute_network" "main" {{
  name                    = "vpc-{team}"
  auto_create_subnetworks = false
  # VULNERABILITY 2: No deletion protection
}}''',
            'variables.tf': f'# Variables for {team} team\nvariable "project_id" {{\n  type = string\n}}',
            'outputs.tf': f'# Outputs for {team} team\noutput "network_id" {{\n  value = google_compute_network.main.id\n}}',
            'network.tf': f'# Network configuration for {team}',
            'security.tf': f'# Security policies for {team}', 
            'monitoring.tf': f'# Monitoring setup for {team}'
        }

    def _fallback_file_content(self, filename: str, team: str) -> str:
        """Generate basic fallback content for individual files"""
        return f"# {filename} for {team.upper()} team\n# Generated content placeholder"

    def _parse_hints(self, response: str) -> List[str]:
        """Parse AI response to extract vulnerability hints"""
        hints = []
        lines = response.split('\n')
        for line in lines:
            if any(char.isdigit() for char in line[:3]) and '-' in line:
                hint = line.split('-', 1)[-1].strip()
                if hint:
                    hints.append(hint)
        return hints[:3] if hints else ["Check security configurations", "Review access controls", "Verify encryption"]

    def _parse_validation_response(self, response: str) -> Dict:
        """Parse AI validation response"""
        try:
            if '{' in response and '}' in response:
                start = response.find('{')
                end = response.rfind('}') + 1
                return json.loads(response[start:end])
        except:
            pass
        
        # Fallback validation
        return {
            "is_valid": True,
            "score": 7,
            "feedback": "Security improvement suggestion received",
            "vulnerability_type": "configuration",
            "improvement_suggestions": ["Consider additional security measures"]
        }

    def get_context_specific_guidance(self, team: str, current_file: str) -> str:
        """Get context-specific guidance with concrete examples based on current file and team"""

        # Default guidance for any file
        default_guidance = {
            'red': [
                "Try: 'SSH port 22 is open to the internet'",
                "Try: 'Firewall allows all traffic from 0.0.0.0/0'",
                "Try: 'No encryption enabled for storage'",
                "Try: 'Default service account has excessive permissions'"
            ],
            'blue': [
                "Try: 'Restrict SSH to specific IP ranges'",
                "Try: 'Enable firewall logging and monitoring'",
                "Try: 'Implement disk encryption'",
                "Try: 'Use custom service accounts with minimal permissions'"
            ]
        }

        file_guidance = {
            'firewall.tf': {
                'red': [
                    "Try: 'SSH port 22 is exposed to 0.0.0.0/0'",
                    "Try: 'Firewall rule allows all ports from internet'",
                    "Try: 'No source IP restrictions on critical services'",
                    "Try: 'Missing egress filtering rules'"
                ],
                'blue': [
                    "Try: 'Restrict SSH access to specific IP ranges'",
                    "Try: 'Implement least privilege firewall rules'",
                    "Try: 'Add explicit deny rules for unused ports'",
                    "Try: 'Enable firewall logging for security monitoring'"
                ]
            },
            'compute.tf': {
                'red': [
                    "Try: 'VM instances have unencrypted disks'",
                    "Try: 'SSH keys are hardcoded in metadata'",
                    "Try: 'Using default service account with broad permissions'",
                    "Try: 'No automatic security updates configured'"
                ],
                'blue': [
                    "Try: 'Enable disk encryption with customer managed keys'",
                    "Try: 'Use managed SSH keys with automatic rotation'",
                    "Try: 'Create custom service account with minimal permissions'",
                    "Try: 'Configure automatic security patching'"
                ]
            },
            'networking.tf': {
                'red': [
                    "Try: 'Private Google Access is disabled'",
                    "Try: 'NAT gateway has no logging enabled'",
                    "Try: 'Subnet CIDR ranges are too broad'",
                    "Try: 'No VPC flow logs for monitoring'"
                ],
                'blue': [
                    "Try: 'Enable private Google access for secure API calls'",
                    "Try: 'Configure NAT gateway with comprehensive logging'",
                    "Try: 'Implement proper network segmentation'",
                    "Try: 'Add VPC flow logs for traffic monitoring'"
                ]
            },
            'main.tf': {
                'red': [
                    "Try: 'No project validation in variables'",
                    "Try: 'Missing resource deletion protection'",
                    "Try: 'Terraform state not encrypted'",
                    "Try: 'No backend configuration security'"
                ],
                'blue': [
                    "Try: 'Add project ID validation'",
                    "Try: 'Enable deletion protection for critical resources'",
                    "Try: 'Configure encrypted remote state backend'",
                    "Try: 'Implement state locking mechanism'"
                ]
            }
        }

        # Get file-specific guidance or fall back to default
        guidance = file_guidance.get(current_file, {}).get(team, default_guidance.get(team, []))

        if guidance:
            header = f"\n💡 **{team.upper()} TEAM EXAMPLES for {current_file}:**\n"
            examples = "\n".join([f"   {tip}" for tip in guidance[:3]])  # Show top 3 examples
            footer = f"\n\n🎯 **TIP:** Be specific about the security issue and how it could be exploited/fixed!"
            return header + examples + footer

        return f"\n💡 **{team.upper()} TEAM:** Describe specific security vulnerabilities or controls for {current_file}"

    def validate_suggestion_with_vector_store(self, suggestion: str, team: str, context: str = "", current_file: str = "main.tf") -> Dict:
        """Enhanced validation with context-aware feedback and natural language processing"""
        try:
            import re

            # Enhanced natural language processing
            suggestion_lower = suggestion.lower()

            # Context-specific keywords for better matching
            file_keywords = {
                'firewall.tf': ['firewall', 'port', 'ssh', 'rule', 'ingress', 'egress', '22', '0.0.0.0', 'source', 'allow', 'deny'],
                'compute.tf': ['instance', 'vm', 'disk', 'encryption', 'service account', 'ssh key', 'metadata', 'boot disk'],
                'networking.tf': ['vpc', 'subnet', 'nat', 'private access', 'network', 'routing', 'gateway', 'flow logs']
            }

            # Check for file-specific context
            file_context_bonus = 0
            if current_file in file_keywords:
                matching_keywords = sum(1 for keyword in file_keywords[current_file] if keyword in suggestion_lower)
                file_context_bonus = min(matching_keywords * 8, 25)  # Max 25 bonus points

            if team == 'red':
                # Enhanced attack pattern matching with flexible patterns
                attack_patterns = [
                    # SSH vulnerabilities - multiple ways to express
                    (r'ssh.*(?:port.*22|22.*port).*(?:open|exposed|allow).*(?:internet|0\.0\.0\.0|world|public)', 'SSH port 22 exposed to internet - CRITICAL vulnerability! 🚨', 95),
                    (r'ssh.*(?:open|exposed|accessible).*(?:internet|public|world|0\.0\.0\.0)', 'SSH exposed to public internet! 🚨', 90),
                    (r'port.*22.*(?:open|exposed).*(?:internet|public|0\.0\.0\.0)', 'Port 22 open to internet! 🚨', 90),
                    (r'ssh.*(?:access|connection).*(?:unrestricted|public|open)', 'Unrestricted SSH access! 🚨', 85),

                    # Firewall issues - broader patterns
                    (r'firewall.*(?:allow|permit).*(?:all|any|everything).*(?:port|traffic|protocol)', 'Overly permissive firewall rules! 🔓', 85),
                    (r'firewall.*(?:rule|policy).*(?:0\.0\.0\.0|allow.*all|permit.*all)', 'Firewall allows all traffic! 🔓', 85),
                    (r'(?:all.*port|any.*port|port.*range).*(?:open|allow|exposed)', 'All ports allowed - major security risk! 🔓', 80),
                    (r'firewall.*(?:permissive|wide.*open|unrestricted)', 'Permissive firewall configuration! 🔓', 75),

                    # Encryption issues
                    (r'(?:disk|storage|volume).*(?:not.*encrypt|unencrypt|no.*encrypt)', 'Unencrypted storage vulnerability! 💾', 80),
                    (r'(?:encrypt|encryption).*(?:disabled|missing|not.*enabled|off)', 'Encryption not enabled! 💾', 80),
                    (r'(?:vm|instance|compute).*(?:disk|storage).*(?:unencrypt|not.*encrypt)', 'VM disks not encrypted! 💾', 75),

                    # Service account issues
                    (r'(?:default|compute).*service.*account.*(?:broad|excessive|admin|full)', 'Default service account with excessive permissions! 👤', 80),
                    (r'service.*account.*(?:default|broad.*permission|excessive|unrestricted)', 'Service account security issue! 👤', 75),

                    # Credential issues
                    (r'(?:hardcoded|hard.*coded|embedded|static).*(?:key|password|credential|secret)', 'Hardcoded credentials security risk! 🔑', 85),
                    (r'(?:ssh.*key|api.*key|password).*(?:hardcoded|embedded|static|plain.*text)', 'Hardcoded secrets found! 🔑', 80),

                    # Network security
                    (r'(?:private.*google.*access|google.*access).*(?:disabled|off|false|not.*enabled)', 'Private Google Access disabled! 🌐', 70),
                    (r'nat.*gateway.*(?:no.*log|logging.*disabled|not.*logged)', 'NAT gateway logging disabled! 🚪', 65),
                    (r'(?:vpc.*flow.*log|flow.*log).*(?:disabled|missing|not.*enabled)', 'VPC flow logs missing! 💥', 65),

                    # General security patterns
                    (r'(?:log|logging|monitor|monitoring).*(?:disabled|missing|not.*enabled|off)', 'Security logging/monitoring disabled! 📊', 60),
                    (r'(?:no.*validation|validation.*missing|not.*validated)', 'Input validation missing! ⚠️', 55),
                    (r'(?:deletion.*protect|protect.*deletion).*(?:disabled|false|off)', 'Resource deletion protection disabled! 🔒', 55)
                ]

                pattern_match = None
                pattern_score = 0
                for pattern, description, score in attack_patterns:
                    if re.search(pattern, suggestion_lower):
                        pattern_match = description
                        pattern_score = score
                        break

                # Use vector store for additional validation
                evaluation = self.vector_store.evaluate_suggestion(f"{suggestion} {context}".strip(), team)
                vector_score = evaluation.get("score", 0) if evaluation.get("valid", False) else 0

                # Combine pattern matching and vector store results
                final_score = max(pattern_score, vector_score) + file_context_bonus

                # Bonus for detailed explanations
                if len(suggestion.split()) > 15:
                    final_score += 10
                elif len(suggestion.split()) > 8:
                    final_score += 5

                is_valid = final_score >= 45 or pattern_match is not None

                if is_valid:
                    feedback = f"🔴 **ATTACK VECTOR IDENTIFIED!**\n"
                    if pattern_match:
                        feedback += f"**Vulnerability:** {pattern_match}\n"
                    feedback += f"**Attack Score:** {final_score}/100\n"
                    feedback += f"**Points Earned:** {final_score}\n"
                    if vector_score > 0:
                        feedback += f"**AI Confidence:** {vector_score}%\n"
                    feedback += "**Impact:** This vulnerability could be exploited by attackers! 💥"
                else:
                    feedback = f"❌ **Attack not recognized.** Your suggestion needs to be more specific about vulnerabilities."
                    feedback += self.get_context_specific_guidance('red', current_file)

                return {
                    "valid": is_valid,
                    "points": final_score if is_valid else 0,
                    "similarity_score": max(pattern_score, vector_score),
                    "reason": pattern_match or evaluation.get("reason", "Pattern not matched"),
                    "feedback": feedback,
                    "pattern_match": pattern_match,
                    "file_context": current_file
                }

            else:  # Blue team defenses
                # Enhanced defense pattern matching with flexible patterns
                defense_patterns = [
                    # SSH security improvements
                    (r'restrict.*ssh.*(?:access|ip|range|specific|source)', 'SSH access restriction implemented - excellent defense! 🛡️', 90),
                    (r'ssh.*(?:restrict|limit|control).*(?:ip|range|access|source)', 'SSH access controls implemented! 🛡️', 85),
                    (r'(?:limit|restrict|control).*ssh.*(?:to|from).*(?:specific|certain|known)', 'SSH access properly restricted! 🛡️', 85),

                    # Encryption improvements
                    (r'enable.*(?:disk.*encrypt|encrypt.*disk|encryption)', 'Disk encryption enabled - strong data protection! 🔒', 85),
                    (r'(?:disk|storage|volume).*encrypt.*(?:enable|implement|configure)', 'Storage encryption implemented! 🔒', 85),
                    (r'(?:implement|configure|enable).*encryption.*(?:disk|storage)', 'Encryption properly configured! 🔒', 80),

                    # Service account security
                    (r'custom.*service.*account.*(?:minimal|least|limited)', 'Custom service account with minimal permissions! 👥', 85),
                    (r'service.*account.*(?:custom|minimal.*permission|least.*privilege)', 'Service account security improved! 👥', 80),
                    (r'(?:create|use|implement).*custom.*service.*account', 'Custom service account implemented! 👥', 75),

                    # Firewall improvements
                    (r'firewall.*(?:rule|policy).*(?:restrict|limit|specific|least.*privilege)', 'Firewall rules properly restricted! 🔥', 80),
                    (r'(?:implement|configure|add).*(?:firewall|security).*(?:rule|policy|control)', 'Firewall security controls added! 🔥', 75),
                    (r'least.*privilege.*(?:firewall|rule|policy|access)', 'Least privilege firewall rules! 🎯', 80),

                    # Logging and monitoring
                    (r'(?:enable|implement|configure).*(?:log|logging|monitor)', 'Security logging enabled - monitoring improvement! 📊', 75),
                    (r'(?:firewall|security|nat|vpc).*(?:log|logging).*(?:enable|implement)', 'Security logging implemented! 📊', 75),
                    (r'vpc.*flow.*log.*(?:enable|implement|configure)', 'VPC flow logs enabled - comprehensive monitoring! 📈', 75),
                    (r'nat.*gateway.*log.*(?:enable|implement)', 'NAT gateway logging enabled! 🌐', 70),

                    # Network security
                    (r'private.*(?:access|google).*(?:enable|implement|configure)', 'Private Google Access enabled - secure API calls! 🔐', 70),
                    (r'(?:enable|implement).*private.*google.*access', 'Private Google Access configured! 🔐', 70),
                    (r'network.*(?:segment|isolation|separation)', 'Network segmentation implemented! 🌐', 75),

                    # General security controls
                    (r'(?:deny.*rule|explicit.*deny|default.*deny)', 'Explicit deny rules - defense in depth! 🚫', 75),
                    (r'(?:patch|update).*(?:automat|schedul|regular)', 'Automated security updates - proactive defense! 🔄', 70),
                    (r'(?:validation|input.*validation|parameter.*validation)', 'Input validation implemented! ✅', 65),
                    (r'(?:deletion.*protect|protect.*deletion).*(?:enable|implement)', 'Resource deletion protection enabled! 🔒', 65),
                    (r'(?:backup|snapshot).*(?:automat|schedul|regular)', 'Automated backups configured! 💾', 60)
                ]

                pattern_match = None
                pattern_score = 0
                for pattern, description, score in defense_patterns:
                    if re.search(pattern, suggestion_lower):
                        pattern_match = description
                        pattern_score = score
                        break

                # Use vector store for additional validation
                evaluation = self.vector_store.evaluate_suggestion(f"{suggestion} {context}".strip(), team)
                vector_score = evaluation.get("score", 0) if evaluation.get("valid", False) else 0

                # Combine pattern matching and vector store results
                final_score = max(pattern_score, vector_score) + file_context_bonus

                # Bonus for detailed explanations
                if len(suggestion.split()) > 15:
                    final_score += 15
                elif len(suggestion.split()) > 8:
                    final_score += 8

                is_valid = final_score >= 50 or pattern_match is not None

                if is_valid:
                    feedback = f"🔵 **DEFENSE STRATEGY APPROVED!**\n"
                    if pattern_match:
                        feedback += f"**Security Control:** {pattern_match}\n"
                    feedback += f"**Defense Score:** {final_score}/100\n"
                    feedback += f"**Points Earned:** {final_score}\n"
                    if vector_score > 0:
                        feedback += f"**AI Confidence:** {vector_score}%\n"
                    feedback += "**Impact:** This defense strengthens your security posture! 🛡️"
                else:
                    feedback = f"❌ **Defense strategy not recognized.** Be more specific about security controls."
                    feedback += self.get_context_specific_guidance('blue', current_file)

                return {
                    "valid": is_valid,
                    "points": final_score if is_valid else 0,
                    "similarity_score": max(pattern_score, vector_score),
                    "reason": pattern_match or evaluation.get("reason", "Pattern not matched"),
                    "feedback": feedback,
                    "pattern_match": pattern_match,
                    "file_context": current_file
                }

        except Exception as e:
            print(f"Error validating suggestion with vector store: {e}")
            return {
                "valid": False,
                "points": 0,
                "similarity_score": 0,
                "reason": "Error during validation",
                "feedback": f"⚠️ **Error processing suggestion.** Please try again with a different approach.\n{self.get_context_specific_guidance(team, current_file)}"
            }

        except Exception as e:
            print(f"Error validating suggestion with vector store: {e}")
            return {
                "valid": False,
                "points": 0,
                "similarity_score": 0,
                "reason": "Error during validation",
                "feedback": "Unable to validate suggestion at this time."
            }

    def _generate_feedback(self, evaluation: Dict, team: str) -> str:
        """Generate educational feedback based on evaluation results"""
        category = evaluation.get("category", "security")
        score = evaluation.get("score", 0)
        matched_text = evaluation.get("matched_text", "")

        if team.lower() == "red":
            if score >= 90:
                return f"Excellent attack vector identification! Your suggestion closely matches: '{matched_text}'. This is a critical {category} vulnerability that could be exploited."
            elif score >= 80:
                return f"Good attack strategy! Your approach aligns with known {category} attack patterns. Consider expanding on the specific exploitation techniques."
            elif score >= 70:
                return f"Valid attack concept for {category}. Your suggestion shows understanding of the vulnerability, but could be more detailed about the exploitation method."
            else:
                return f"Your attack suggestion touches on {category} concepts but needs more specificity about how the vulnerability would be exploited."
        else:  # Blue team
            if score >= 90:
                return f"Outstanding defense strategy! Your solution perfectly addresses: '{matched_text}'. This is exactly how to mitigate this {category} vulnerability."
            elif score >= 80:
                return f"Strong defensive approach! Your suggestion aligns well with {category} security best practices. This would effectively reduce the attack surface."
            elif score >= 70:
                return f"Good security thinking for {category}. Your defense strategy is on the right track but could include more implementation details."
            else:
                return f"Your defense suggestion addresses {category} but needs more specific technical details about how to implement the security control."

    def get_vector_store_stats(self) -> Dict:
        """Get statistics about the vulnerability vector store"""
        return self.vector_store.get_vulnerability_stats()

    def add_custom_vulnerability(self, vulnerability_data: Dict) -> bool:
        """Add a custom vulnerability to the vector store"""
        try:
            vulnerability = VulnerabilityEntry(**vulnerability_data)
            self.vector_store.add_vulnerability(vulnerability)
            self.vector_store.save_store()
            return True
        except Exception as e:
            print(f"Error adding custom vulnerability: {e}")
            return False
