import json
import time
import os
import random
from typing import Dict, List, Any, Optional
from datetime import datetime

class PlayerVsPlayerGame:
    def __init__(self, red_ai, blue_ai, infrastructure_generator, max_time_minutes=30, technology='terraform'):
        self.red_ai = red_ai
        self.blue_ai = blue_ai
        self.infrastructure_generator = infrastructure_generator  # Technology-specific generator
        self.technology = technology  # 'terraform' or 'kubernetes'
        self.max_time_minutes = max_time_minutes
        self.start_time = None
        self.end_time = None
        self.is_active = False
        
        # Team management
        self.red_team_players = []
        self.blue_team_players = []
        
        # Game state
        self.vulnerabilities = []  # List of bugs/vulnerabilities in the code
        self.discovered_bugs = {}  # bug_id -> {"team": "red/blue", "player": "player_id", "timestamp": datetime}
        self.fixed_bugs = {}      # bug_id -> {"team": "blue", "player": "player_id", "timestamp": datetime}
        
        # Scoring
        self.red_score = 0
        self.blue_score = 0
        self.score_history = []
        
        # Code repository
        self.repository_code = {}  # file_path -> file_content
        self.current_codebase = ""
        
        # Chat history
        self.red_chat_history = []
        self.blue_chat_history = []
        
        # Game events for real-time updates
        self.game_events = []
        
        self._initialize_vulnerabilities()
        self._load_repository_code()

    def _initialize_vulnerabilities(self):
        """Initialize a set of vulnerabilities that can be found in the code"""
        self.vulnerabilities = [
            {
                "id": "vuln_001",
                "type": "SQL Injection",
                "file": "vulnerable_app/app.py",
                "line_range": [60, 70],
                "description": "Search query uses string concatenation instead of parameterized queries",
                "severity": "high",
                "points": 25,
                "discovered": False,
                "fixed": False
            },
            {
                "id": "vuln_002",
                "type": "Weak Password Hashing",
                "file": "vulnerable_app/app.py",
                "line_range": [80, 85],
                "description": "MD5 used for password hashing instead of bcrypt/Argon2",
                "severity": "high",
                "points": 20,
                "discovered": False,
                "fixed": False
            },
            {
                "id": "vuln_003",
                "type": "Hardcoded Secret Key",
                "file": "vulnerable_app/app.py",
                "line_range": [15, 16],
                "description": "Flask secret key is hardcoded and easily guessable",
                "severity": "high",
                "points": 15,
                "discovered": False,
                "fixed": False
            },
            {
                "id": "vuln_004",
                "type": "Missing Input Validation",
                "file": "vulnerable_app/app.py",
                "line_range": [110, 120],
                "description": "User registration accepts any input without validation",
                "severity": "medium",
                "points": 10,
                "discovered": False,
                "fixed": False
            },
            {
                "id": "vuln_005",
                "type": "Insecure Direct Object Reference",
                "file": "vulnerable_app/app.py",
                "line_range": [150, 160],
                "description": "Admin panel accessible to any logged-in user",
                "severity": "high",
                "points": 20,
                "discovered": False,
                "fixed": False
            },
            {
                "id": "vuln_006",
                "type": "Cross-Site Scripting (XSS)",
                "file": "vulnerable_app/templates/profile.html",
                "line_range": [35, 40],
                "description": "User comment displayed without HTML escaping",
                "severity": "medium",
                "points": 15,
                "discovered": False,
                "fixed": False
            },
            {
                "id": "vuln_007",
                "type": "Missing API Authentication",
                "file": "vulnerable_app/app.py",
                "line_range": [180, 190],
                "description": "API endpoints expose user data without authentication",
                "severity": "medium",
                "points": 12,
                "discovered": False,
                "fixed": False
            },
            {
                "id": "vuln_008",
                "type": "Command Injection",
                "file": "vulnerable_app/app.py",
                "line_range": [200, 210],
                "description": "User input passed directly to shell command in backup function",
                "severity": "critical",
                "points": 30,
                "discovered": False,
                "fixed": False
            }
        ]

    def _load_repository_code(self):
        """Generate technology-specific infrastructure code for display in the editor"""
        try:
            if self.technology == 'kubernetes':
                self._generate_kubernetes_repository()
            else:
                self._generate_terraform_repository()
        except Exception as e:
            print(f"Error generating repository code: {e}")
            import traceback
            traceback.print_exc()
            # Fallback with sample code
            self.repository_code = {
                "main.tf": "# Sample Terraform code\nresource \"google_compute_instance\" \"example\" {\n  name = \"example\"\n}",
                "variables.tf": "# Sample variables\nvariable \"project_id\" {\n  description = \"GCP Project ID\"\n}"
            }

    def _generate_kubernetes_repository(self):
        """Generate Kubernetes manifests and Helm charts with vulnerabilities"""
        # Generate multiple Kubernetes manifests using the infrastructure generator
        themes = [
            "Insecure Pod Security Context",
            "Missing Network Policies",
            "Excessive RBAC Permissions",
            "Insecure Container Images",
            "Missing Resource Limits",
            "Exposed Secrets in Environment Variables",
            "Privileged Container Access",
            "Insecure Service Account Configuration"
        ]

        self.repository_code = {}

        for i, theme in enumerate(themes):
            # Generate themed Kubernetes manifests
            manifest_content = self.infrastructure_generator.generate_infrastructure(theme)
            filename = f"k8s-manifest-{i+1}.yaml"
            self.repository_code[filename] = manifest_content

        # Add a Helm chart structure
        self.repository_code["helm/Chart.yaml"] = """apiVersion: v2
name: vulnerable-app
description: A vulnerable Kubernetes application for security training
version: 0.1.0
appVersion: "1.0"
"""

        self.repository_code["helm/values.yaml"] = """# Vulnerable values.yaml with security issues
replicaCount: 1

image:
  repository: nginx
  tag: "latest"  # Vulnerability: Using latest tag
  pullPolicy: Always

service:
  type: ClusterIP
  port: 80

# Vulnerability: No security context defined
securityContext: {}

# Vulnerability: No resource limits
resources: {}

# Vulnerability: Privileged access
privileged: true
"""

    def _generate_terraform_repository(self):
        """Generate Terraform infrastructure code with vulnerabilities"""
        # Generate multiple Terraform files using the infrastructure generator
        themes = [
            "Exposed Database on the Internet",
            "Insecure Network Firewall with 'allow all' rules",
            "Unencrypted Storage Buckets",
            "Overprivileged Service Accounts",
            "Missing VPC Security Controls",
            "Insecure Load Balancer Configuration",
            "Weak IAM Policies",
            "Unmonitored Infrastructure Resources"
        ]

        self.repository_code = {}

        for i, theme in enumerate(themes):
            # Generate themed Terraform code
            terraform_content = self.infrastructure_generator.generate_infrastructure(theme)
            filename = f"infrastructure-{i+1}.tf"
            self.repository_code[filename] = terraform_content

        # Add common Terraform files
        self.repository_code["variables.tf"] = """# Variables with security issues
variable "project_id" {
  description = "GCP Project ID"
  type        = string
  # Vulnerability: No validation
}

variable "region" {
  description = "GCP Region"
  type        = string
  default     = "us-central1"
}

variable "database_password" {
  description = "Database password"
  type        = string
  # Vulnerability: No sensitive flag
}
"""

        self.repository_code["outputs.tf"] = """# Outputs with potential information disclosure
output "database_ip" {
  description = "Database IP address"
  value       = google_sql_database_instance.main.ip_address.0.ip_address
  # Vulnerability: Sensitive data in output
}

output "admin_password" {
  description = "Admin password"
  value       = random_password.admin.result
  # Vulnerability: Password in output without sensitive flag
}
"""

    def start_game(self):
        """Start the PvP game"""
        self.start_time = datetime.now()
        self.is_active = True
        self.red_score = 0
        self.blue_score = 0
        self.score_history = []
        self.game_events = []
        
        # Reset vulnerability states
        for vuln in self.vulnerabilities:
            vuln["discovered"] = False
            vuln["fixed"] = False
        
        self.discovered_bugs = {}
        self.fixed_bugs = {}
        
        # Add game start event
        self._add_game_event("game_start", {
            "message": "PvP Cybersecurity Battle has begun!",
            "timestamp": self.start_time.isoformat()
        })
        
        return {
            "status": "started",
            "start_time": self.start_time.isoformat(),
            "max_time_minutes": self.max_time_minutes,
            "vulnerabilities_count": len(self.vulnerabilities),
            "repository_files": list(self.repository_code.keys())
        }

    def end_game(self):
        """End the PvP game"""
        self.end_time = datetime.now()
        self.is_active = False
        
        winner = self._determine_winner()
        
        self._add_game_event("game_end", {
            "message": f"Game ended! Winner: {winner}",
            "final_scores": {"red": self.red_score, "blue": self.blue_score},
            "timestamp": self.end_time.isoformat()
        })
        
        return {
            "status": "ended",
            "winner": winner,
            "final_scores": {"red": self.red_score, "blue": self.blue_score},
            "duration_minutes": (self.end_time - self.start_time).total_seconds() / 60,
            "game_summary": self._generate_game_summary()
        }

    def add_player(self, player_id: str, team: str) -> bool:
        """Add a player to a team"""
        if team == "red":
            if player_id not in self.red_team_players:
                self.red_team_players.append(player_id)
                self._add_game_event("player_joined", {
                    "player_id": player_id,
                    "team": team,
                    "message": f"Player {player_id} joined the Red Team"
                })
                return True
        elif team == "blue":
            if player_id not in self.blue_team_players:
                self.blue_team_players.append(player_id)
                self._add_game_event("player_joined", {
                    "player_id": player_id,
                    "team": team,
                    "message": f"Player {player_id} joined the Blue Team"
                })
                return True
        return False

    def remove_player(self, player_id: str) -> bool:
        """Remove a player from their team"""
        if player_id in self.red_team_players:
            self.red_team_players.remove(player_id)
            self._add_game_event("player_left", {
                "player_id": player_id,
                "team": "red",
                "message": f"Player {player_id} left the Red Team"
            })
            return True
        elif player_id in self.blue_team_players:
            self.blue_team_players.remove(player_id)
            self._add_game_event("player_left", {
                "player_id": player_id,
                "team": "blue", 
                "message": f"Player {player_id} left the Blue Team"
            })
            return True
        return False

    def report_bug_by_line(self, team: str, file_name: str, line_number: int) -> Dict[str, Any]:
        """Report a bug discovery by file and line number"""
        if not self.is_active:
            return {"error": "Game is not active"}

        # Find matching vulnerability
        matching_vuln = None
        for vuln in self.vulnerabilities:
            if (vuln['file'] == file_name and
                vuln['line_range'][0] <= line_number <= vuln['line_range'][1]):
                matching_vuln = vuln
                break

        if not matching_vuln:
            return {'success': False, 'message': 'No vulnerability found at this location'}

        # Check if already fixed by blue team
        if matching_vuln['fixed']:
            return {
                'success': False,
                'message': 'Blue team already fixed this vulnerability - cannot exploit!'
            }

        # Check if already discovered
        if matching_vuln['discovered']:
            return {
                'success': False,
                'message': 'Vulnerability already discovered'
            }

        # Mark as discovered
        matching_vuln['discovered'] = True
        discovery_time = datetime.now()
        self.discovered_bugs[matching_vuln['id']] = {
            "team": team,
            "timestamp": discovery_time
        }

        # Award points
        points_awarded = matching_vuln['points']
        if team == 'red':
            self.red_score += points_awarded
        elif team == 'blue':
            self.blue_score += points_awarded

        # Record score change
        self.score_history.append({
            "timestamp": discovery_time.isoformat(),
            "team": team,
            "action": "bug_discovery",
            "bug_id": matching_vuln['id'],
            "points": points_awarded,
            "red_score": self.red_score,
            "blue_score": self.blue_score
        })

        # Add game event
        self._add_game_event("bug_discovered", {
            "team": team,
            "bug_id": matching_vuln['id'],
            "bug_type": matching_vuln["type"],
            "severity": matching_vuln["severity"],
            "points": points_awarded,
            "message": f"{team.upper()} team discovered: {matching_vuln['type']} ({matching_vuln['severity']} severity)"
        })

        return {
            'success': True,
            'vulnerability': matching_vuln,
            'points_awarded': points_awarded
        }

    def discover_bug(self, player_id: str, team: str, bug_id: str) -> Dict[str, Any]:
        """Handle a player discovering a bug"""
        if not self.is_active:
            return {"error": "Game is not active"}

        # Find the vulnerability
        vuln = next((v for v in self.vulnerabilities if v["id"] == bug_id), None)
        if not vuln:
            return {"error": "Invalid bug ID"}

        # Check if already discovered
        if vuln["discovered"]:
            existing_discovery = self.discovered_bugs.get(bug_id)
            if existing_discovery:
                return {
                    "error": "Bug already discovered",
                    "discovered_by": existing_discovery["team"],
                    "discovered_at": existing_discovery["timestamp"].isoformat()
                }

        # Validate team membership
        if team == "red" and player_id not in self.red_team_players:
            return {"error": "Player not on red team"}
        elif team == "blue" and player_id not in self.blue_team_players:
            return {"error": "Player not on blue team"}

        # Record the discovery
        discovery_time = datetime.now()
        vuln["discovered"] = True
        self.discovered_bugs[bug_id] = {
            "team": team,
            "player": player_id,
            "timestamp": discovery_time
        }

        # Award points (red team gets points for discovering, blue team gets points for finding to fix)
        points_awarded = vuln["points"]
        if team == "red":
            self.red_score += points_awarded
        else:
            self.blue_score += points_awarded

        # Record score change
        self.score_history.append({
            "timestamp": discovery_time.isoformat(),
            "team": team,
            "player": player_id,
            "action": "bug_discovery",
            "bug_id": bug_id,
            "points": points_awarded,
            "red_score": self.red_score,
            "blue_score": self.blue_score
        })

        # Add game event
        self._add_game_event("bug_discovered", {
            "team": team,
            "player": player_id,
            "bug_id": bug_id,
            "bug_type": vuln["type"],
            "severity": vuln["severity"],
            "points": points_awarded,
            "message": f"{team.upper()} team discovered: {vuln['type']} ({vuln['severity']} severity)"
        })

        return {
            "success": True,
            "bug_type": vuln["type"],
            "severity": vuln["severity"],
            "points_awarded": points_awarded,
            "team_score": self.red_score if team == "red" else self.blue_score
        }

    def fix_bug(self, player_id: str, bug_id: str, fix_description: str) -> Dict[str, Any]:
        """Handle a blue team player fixing a bug"""
        if not self.is_active:
            return {"error": "Game is not active"}

        # Only blue team can fix bugs
        if player_id not in self.blue_team_players:
            return {"error": "Only blue team can fix bugs"}

        # Find the vulnerability
        vuln = next((v for v in self.vulnerabilities if v["id"] == bug_id), None)
        if not vuln:
            return {"error": "Invalid bug ID"}

        # Check if bug was discovered
        if not vuln["discovered"]:
            return {"error": "Bug must be discovered before it can be fixed"}

        # Check if already fixed
        if vuln["fixed"]:
            existing_fix = self.fixed_bugs.get(bug_id)
            if existing_fix:
                return {
                    "error": "Bug already fixed",
                    "fixed_by": existing_fix["player"],
                    "fixed_at": existing_fix["timestamp"].isoformat()
                }

        # Record the fix
        fix_time = datetime.now()
        vuln["fixed"] = True
        self.fixed_bugs[bug_id] = {
            "team": "blue",
            "player": player_id,
            "timestamp": fix_time,
            "description": fix_description
        }

        # Award points for fixing
        fix_points = vuln["points"] + 5  # Bonus points for fixing
        self.blue_score += fix_points

        # Record score change
        self.score_history.append({
            "timestamp": fix_time.isoformat(),
            "team": "blue",
            "player": player_id,
            "action": "bug_fix",
            "bug_id": bug_id,
            "points": fix_points,
            "red_score": self.red_score,
            "blue_score": self.blue_score
        })

        # Add game event
        self._add_game_event("bug_fixed", {
            "team": "blue",
            "player": player_id,
            "bug_id": bug_id,
            "bug_type": vuln["type"],
            "severity": vuln["severity"],
            "points": fix_points,
            "fix_description": fix_description,
            "message": f"BLUE team fixed: {vuln['type']} ({vuln['severity']} severity)"
        })

        return {
            "success": True,
            "bug_type": vuln["type"],
            "severity": vuln["severity"],
            "points_awarded": fix_points,
            "team_score": self.blue_score
        }

    def fix_bug_by_content(self, file_name: str, content: str) -> Dict[str, Any]:
        """Analyze code content to detect if vulnerabilities have been fixed"""
        if not self.is_active:
            return {"error": "Game is not active"}

        # Find vulnerabilities in this file that are discovered but not fixed
        file_vulns = [v for v in self.vulnerabilities
                     if v['file'] == file_name and v['discovered'] and not v['fixed']]

        if not file_vulns:
            return {'success': False, 'message': 'No discovered vulnerabilities to fix in this file'}

        # Simple content analysis to detect fixes
        fixes_detected = []

        for vuln in file_vulns:
            fixed = False

            if vuln['type'] == 'SQL Injection':
                # Check if parameterized queries are used
                if ('cursor.execute(' in content and '?' in content) or \
                   ('execute(' in content and '%s' in content):
                    fixed = True

            elif vuln['type'] == 'Cross-Site Scripting (XSS)':
                # Check if HTML escaping is used
                if '|e}}' in content or 'html.escape(' in content or '|escape' in content:
                    fixed = True

            elif vuln['type'] == 'Weak Password Hashing':
                # Check if bcrypt is used instead of MD5
                if 'bcrypt' in content and 'md5' not in content.lower():
                    fixed = True

            elif vuln['type'] == 'Hardcoded Secret Key':
                # Check if environment variables are used
                if 'os.environ' in content or 'getenv(' in content:
                    fixed = True

            elif vuln['type'] == 'Command Injection':
                # Check if shell=False is used or input validation
                if 'shell=False' in content or ('subprocess.run([' in content and 'shell=True' not in content):
                    fixed = True

            elif vuln['type'] == 'Missing API Authentication':
                # Check if authentication decorators or checks are added
                if '@login_required' in content or 'check_auth(' in content or 'authenticate(' in content:
                    fixed = True

            elif vuln['type'] == 'Insecure Direct Object Reference':
                # Check if authorization checks are added
                if 'check_permission(' in content or 'authorize(' in content or 'current_user.id' in content:
                    fixed = True

            if fixed:
                # Mark vulnerability as fixed
                vuln['fixed'] = True
                fix_time = datetime.now()
                self.fixed_bugs[vuln['id']] = {
                    "team": "blue",
                    "timestamp": fix_time,
                    "description": f"Automated fix detection for {vuln['type']}"
                }

                # Award points for fixing
                fix_points = vuln["points"] + 5  # Bonus points for fixing
                self.blue_score += fix_points

                # Record score change
                self.score_history.append({
                    "timestamp": fix_time.isoformat(),
                    "team": "blue",
                    "action": "bug_fix",
                    "bug_id": vuln['id'],
                    "points": fix_points,
                    "red_score": self.red_score,
                    "blue_score": self.blue_score
                })

                # Add game event
                self._add_game_event("bug_fixed", {
                    "team": "blue",
                    "bug_id": vuln['id'],
                    "bug_type": vuln["type"],
                    "severity": vuln["severity"],
                    "points": fix_points,
                    "message": f"BLUE team fixed: {vuln['type']} ({vuln['severity']} severity)"
                })

                fixes_detected.append({
                    'vulnerability_type': vuln['type'],
                    'points_awarded': fix_points
                })

        if fixes_detected:
            return {
                'success': True,
                'fixes': fixes_detected,
                'total_points': sum(f['points_awarded'] for f in fixes_detected)
            }
        else:
            return {'success': False, 'message': 'No vulnerability fixes detected in the code changes'}

    def get_ai_assistance(self, player_id: str, team: str, query: str) -> Dict[str, Any]:
        """Get AI assistance for a player"""
        if not self.is_active:
            return {"error": "Game is not active"}

        # Allow demo players (for testing/presentation)
        is_demo_player = "demo" in player_id.lower()

        # Validate team membership (skip for demo players)
        if not is_demo_player:
            if team == "red" and player_id not in self.red_team_players:
                return {"error": "Player not on red team"}
            elif team == "blue" and player_id not in self.blue_team_players:
                return {"error": "Player not on blue team"}

        try:
            if team == "red":
                # Red team gets help with exploitation
                response = self._get_red_ai_assistance(query)
            else:
                # Blue team gets help with defense/fixing
                response = self._get_blue_ai_assistance(query)

            # Add to chat history
            chat_entry = {
                "timestamp": datetime.now().isoformat(),
                "player": player_id,
                "query": query,
                "response": response,
                "type": "ai_assistance"
            }

            if team == "red":
                self.red_chat_history.append(chat_entry)
            else:
                self.blue_chat_history.append(chat_entry)

            return {
                "success": True,
                "response": response,
                "timestamp": chat_entry["timestamp"]
            }

        except Exception as e:
            return {"error": f"AI assistance failed: {str(e)}"}

    def validate_player_suggestion(self, player_id: str, team: str, suggestion: str, current_file: str = "main.tf") -> Dict:
        """Validate a player's security suggestion and award points"""
        try:
            # Allow demo players (for testing/presentation)
            is_demo_player = "demo" in player_id.lower()

            # Check if player is on the correct team (skip for demo players)
            if not is_demo_player:
                if team == "red" and player_id not in self.red_team_players:
                    return {"error": "Player not on red team"}
                elif team == "blue" and player_id not in self.blue_team_players:
                    return {"error": "Player not on blue team"}

            # Get file content for context
            file_content = self.repository_code.get(current_file, "")
            if not file_content:
                file_content = "# Sample infrastructure code for analysis"

            # Use dynamic AI validation instead of hardcoded patterns
            validation_result = self._validate_suggestion_with_ai(
                suggestion, team, current_file, file_content
            )

            # Extract validation details
            is_correct = validation_result.get('is_valid', False)
            points_awarded = validation_result.get('points', 0)
            feedback = validation_result.get('feedback', 'No feedback available')
            category = validation_result.get('category', 'general')

            # Update player score
            if team == "red":
                self.red_score += points_awarded
            else:
                self.blue_score += points_awarded

            # Add to game events
            self._add_game_event("suggestion_validated", {
                "player_id": player_id,
                "team": team,
                "suggestion": suggestion[:100] + "..." if len(suggestion) > 100 else suggestion,
                "is_correct": is_correct,
                "points": points_awarded,
                "category": category,
                "file": current_file,
                "timestamp": datetime.now().isoformat()
            })

            # Create response message
            if is_correct:
                if points_awarded >= 8:
                    response_msg = f"🎯 Excellent! Your {category} suggestion is spot-on! +{points_awarded} points!"
                elif points_awarded >= 5:
                    response_msg = f"✅ Good suggestion! You identified a {category} issue. +{points_awarded} points!"
                else:
                    response_msg = f"👍 Correct direction! Your {category} suggestion is valid. +{points_awarded} points!"
            else:
                response_msg = f"❌ Not quite right. {feedback} Try to be more specific about the security vulnerability."

            return {
                "success": True,
                "is_correct": is_correct,
                "points_awarded": points_awarded,
                "response": response_msg,
                "feedback": feedback,
                "category": category,
                "team_score": self.red_score if team == "red" else self.blue_score,
                "validation_details": validation_result
            }

        except Exception as e:
            return {"error": f"Validation failed: {str(e)}"}

    def _validate_suggestion_with_ai(self, suggestion: str, team: str, current_file: str, file_content: str) -> Dict:
        """Dynamic AI-based validation using similarity matching and context analysis"""
        try:
            # Generate dynamic security context based on the file content and technology
            security_context = self._generate_security_context(file_content, current_file)

            # Analyze the suggestion using AI similarity matching
            analysis_result = self._analyze_suggestion_similarity(
                suggestion, team, security_context, file_content
            )

            return analysis_result

        except Exception as e:
            return {
                "is_valid": False,
                "points": 0,
                "feedback": f"AI validation error: {str(e)}",
                "category": "error"
            }

    def _generate_security_context(self, file_content: str, current_file: str) -> Dict:
        """Generate dynamic security context based on file content"""
        try:
            # Determine technology type
            is_kubernetes = current_file.endswith(('.yaml', '.yml')) or 'apiVersion' in file_content
            is_terraform = current_file.endswith('.tf') or 'resource' in file_content

            # Generate AI-based security analysis of the current code
            if is_kubernetes:
                context = self._analyze_kubernetes_security(file_content)
            elif is_terraform:
                context = self._analyze_terraform_security(file_content)
            else:
                context = self._analyze_generic_security(file_content)

            return context

        except Exception as e:
            return {
                "vulnerabilities": ["Generic security analysis failed"],
                "security_controls": ["Basic security measures"],
                "technology": "unknown"
            }

    def _analyze_suggestion_similarity(self, suggestion: str, team: str, security_context: Dict, file_content: str) -> Dict:
        """Analyze suggestion using AI similarity matching"""
        try:
            # Try to import AI libraries for similarity analysis
            from sentence_transformers import SentenceTransformer
            import numpy as np

            # Load pre-trained model for semantic similarity
            model = SentenceTransformer('all-MiniLM-L6-v2')

            # Get relevant context based on team
            if team == "red":
                target_concepts = security_context.get("vulnerabilities", [])
                team_context = "attack vectors, vulnerabilities, exploitation methods"
            else:
                target_concepts = security_context.get("security_controls", [])
                team_context = "security controls, defense mechanisms, hardening measures"

            # Calculate similarity scores
            suggestion_embedding = model.encode([suggestion])
            concept_embeddings = model.encode(target_concepts + [team_context])

            # Compute cosine similarity
            similarities = np.dot(suggestion_embedding, concept_embeddings.T) / (
                np.linalg.norm(suggestion_embedding) * np.linalg.norm(concept_embeddings, axis=1)
            )

            max_similarity = float(np.max(similarities))
            best_match_idx = int(np.argmax(similarities))

            # Score based on similarity threshold
            if max_similarity >= 0.7:  # High similarity
                points = min(100, int(max_similarity * 100))
                is_valid = True
                feedback = f"Excellent match! Your suggestion aligns well with {team} team objectives."
            elif max_similarity >= 0.5:  # Medium similarity
                points = min(70, int(max_similarity * 80))
                is_valid = True
                feedback = f"Good suggestion! Partially matches {team} team security concepts."
            elif max_similarity >= 0.3:  # Low similarity
                points = min(40, int(max_similarity * 60))
                is_valid = True
                feedback = f"Basic match. Your suggestion has some relevance to {team} team goals."
            else:  # Very low similarity
                points = 0
                is_valid = False
                feedback = f"Suggestion not recognized. Try to be more specific about {team_context}."

            # Determine category based on best match
            if best_match_idx < len(target_concepts):
                category = "security_analysis"
            else:
                category = "general"

            return {
                "is_valid": is_valid,
                "points": points,
                "feedback": feedback,
                "category": category,
                "similarity_score": max_similarity,
                "matched_concept": target_concepts[best_match_idx] if best_match_idx < len(target_concepts) else team_context
            }

        except ImportError:
            # Fallback to simple keyword matching if sentence-transformers not available
            return self._fallback_keyword_analysis(suggestion, team, security_context)
        except Exception as e:
            return {
                "is_valid": False,
                "points": 0,
                "feedback": f"Analysis error: {str(e)}",
                "category": "error"
            }

    def _analyze_terraform_security(self, file_content: str) -> Dict:
        """Analyze Terraform code for security vulnerabilities and controls"""
        vulnerabilities = []
        security_controls = []

        # Dynamic analysis of Terraform content
        if "0.0.0.0/0" in file_content:
            vulnerabilities.append("Overly permissive network access allowing traffic from anywhere")
        if "port = 22" in file_content and "0.0.0.0/0" in file_content:
            vulnerabilities.append("SSH port exposed to internet without IP restrictions")
        if "publicly_accessible = true" in file_content:
            vulnerabilities.append("Database or service configured as publicly accessible")
        if "encryption" not in file_content.lower():
            vulnerabilities.append("Missing encryption configuration for data protection")
        if "password" in file_content and "=" in file_content:
            vulnerabilities.append("Potential hardcoded credentials in configuration")

        # Security controls that could be implemented
        security_controls.append("Restrict network access to specific IP ranges")
        security_controls.append("Enable encryption for data at rest and in transit")
        security_controls.append("Implement proper firewall rules and security groups")
        security_controls.append("Configure monitoring and logging for security events")
        security_controls.append("Use secrets management for sensitive credentials")

        return {
            "vulnerabilities": vulnerabilities,
            "security_controls": security_controls,
            "technology": "terraform"
        }

    def _analyze_kubernetes_security(self, file_content: str) -> Dict:
        """Analyze Kubernetes manifests for security vulnerabilities and controls"""
        vulnerabilities = []
        security_controls = []

        # Dynamic analysis of Kubernetes content
        if "privileged: true" in file_content:
            vulnerabilities.append("Container running with privileged access")
        if "runAsRoot" not in file_content:
            vulnerabilities.append("Container may be running as root user")
        if "NetworkPolicy" not in file_content:
            vulnerabilities.append("Missing network policies for pod communication")
        if "resources:" not in file_content:
            vulnerabilities.append("No resource limits defined for containers")
        if "securityContext" not in file_content:
            vulnerabilities.append("Missing security context configuration")

        # Security controls that could be implemented
        security_controls.append("Configure non-root user for container execution")
        security_controls.append("Implement network policies to restrict pod communication")
        security_controls.append("Set resource limits and requests for containers")
        security_controls.append("Enable security contexts with appropriate settings")
        security_controls.append("Use RBAC for proper access control")

        return {
            "vulnerabilities": vulnerabilities,
            "security_controls": security_controls,
            "technology": "kubernetes"
        }

    def _analyze_generic_security(self, file_content: str) -> Dict:
        """Generic security analysis for unknown file types"""
        return {
            "vulnerabilities": [
                "Potential security misconfigurations",
                "Missing access controls",
                "Insufficient monitoring and logging"
            ],
            "security_controls": [
                "Implement proper access controls",
                "Enable security monitoring",
                "Configure encryption where applicable"
            ],
            "technology": "generic"
        }

    def _fallback_keyword_analysis(self, suggestion: str, team: str, security_context: Dict) -> Dict:
        """Fallback keyword-based analysis when AI libraries are not available"""
        suggestion_lower = suggestion.lower()

        # Get context-based keywords
        vulnerabilities = [v.lower() for v in security_context.get("vulnerabilities", [])]
        security_controls = [s.lower() for s in security_context.get("security_controls", [])]

        # Team-specific keywords
        if team == "red":
            attack_keywords = ["exploit", "attack", "vulnerability", "exposed", "open", "accessible", "weak", "insecure"]
            target_concepts = vulnerabilities + attack_keywords
            team_focus = "attack"
        else:
            defense_keywords = ["secure", "fix", "restrict", "enable", "configure", "implement", "protect"]
            target_concepts = security_controls + defense_keywords
            team_focus = "defense"

        # Calculate keyword matches
        matches = 0
        total_keywords = len(target_concepts)
        matched_concepts = []

        for concept in target_concepts:
            if any(word in suggestion_lower for word in concept.split()):
                matches += 1
                matched_concepts.append(concept)

        # Score based on keyword matches
        if matches == 0:
            return {
                "is_valid": False,
                "points": 0,
                "feedback": f"No {team_focus} keywords detected. Be more specific about security concepts.",
                "category": "general"
            }

        # Calculate similarity score based on matches
        similarity_score = matches / max(total_keywords, 1)

        if similarity_score >= 0.3:
            points = min(80, int(similarity_score * 100))
            is_valid = True
            feedback = f"Good {team_focus} suggestion! Matched {matches} security concepts."
        elif similarity_score >= 0.1:
            points = min(50, int(similarity_score * 80))
            is_valid = True
            feedback = f"Basic {team_focus} suggestion. Some security relevance detected."
        else:
            points = 0
            is_valid = False
            feedback = f"Weak {team_focus} suggestion. Try to be more specific about security issues."

        return {
            "is_valid": is_valid,
            "points": points,
            "feedback": feedback,
            "category": "security_analysis",
            "matched_concepts": matched_concepts
        }

    def _get_red_ai_assistance(self, query: str) -> str:
        """Get AI assistance for red team (exploitation focused)"""
        prompt = f"""
        You are a cybersecurity expert helping a red team player in a competitive security exercise.
        The player is looking for vulnerabilities and ways to exploit them in a codebase.

        Player's question: {query}

        Provide helpful guidance on:
        - Common vulnerability patterns to look for
        - Exploitation techniques
        - Code analysis strategies
        - Security testing approaches

        Keep your response concise and educational. Focus on helping them understand security concepts.
        """

        try:
            return self.red_ai.vertex_client.generate_text(prompt)
        except:
            return "I'm here to help you find security vulnerabilities! Look for common issues like SQL injection, XSS, hardcoded secrets, and missing input validation."

    def _get_blue_ai_assistance(self, query: str) -> str:
        """Get AI assistance for blue team (defense/fixing focused)"""
        prompt = f"""
        You are a cybersecurity expert helping a blue team player in a competitive security exercise.
        The player is working on defending systems and fixing security vulnerabilities.

        Player's question: {query}

        Provide helpful guidance on:
        - How to fix common vulnerabilities
        - Secure coding practices
        - Defense strategies
        - Code hardening techniques

        Keep your response concise and educational. Focus on helping them understand how to secure code.
        """

        try:
            return self.blue_ai.vertex_client.generate_text(prompt)
        except:
            return "I'm here to help you secure the code! Focus on input validation, parameterized queries, proper authentication, and secure configuration."

    def get_game_state(self) -> Dict[str, Any]:
        """Get the current game state"""
        return {
            "is_active": self.is_active,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "max_time_minutes": self.max_time_minutes,
            "red_team_players": self.red_team_players,
            "blue_team_players": self.blue_team_players,
            "red_score": self.red_score,
            "blue_score": self.blue_score,
            "vulnerabilities": self.vulnerabilities,
            "discovered_bugs": {k: {**v, "timestamp": v["timestamp"].isoformat()} for k, v in self.discovered_bugs.items()},
            "fixed_bugs": {k: {**v, "timestamp": v["timestamp"].isoformat()} for k, v in self.fixed_bugs.items()},
            "repository_files": list(self.repository_code.keys()),
            "recent_events": self.game_events[-10:] if self.game_events else []
        }

    def get_file_content(self, file_path: str) -> Dict[str, Any]:
        """Get the content of a specific file"""
        if file_path in self.repository_code:
            return {
                "success": True,
                "file_path": file_path,
                "content": self.repository_code[file_path]
            }
        else:
            return {"error": f"File not found: {file_path}"}

    def _add_game_event(self, event_type: str, event_data: Dict[str, Any]):
        """Add a game event for real-time updates"""
        event = {
            "type": event_type,
            "timestamp": datetime.now().isoformat(),
            **event_data
        }
        self.game_events.append(event)

        # Keep only the last 100 events to prevent memory issues
        if len(self.game_events) > 100:
            self.game_events = self.game_events[-100:]

    def _determine_winner(self) -> str:
        """Determine the winner based on scores"""
        if self.red_score > self.blue_score:
            return "Red Team"
        elif self.blue_score > self.red_score:
            return "Blue Team"
        else:
            return "Tie"

    def _generate_game_summary(self) -> Dict[str, Any]:
        """Generate a summary of the game"""
        total_vulnerabilities = len(self.vulnerabilities)
        discovered_count = len(self.discovered_bugs)
        fixed_count = len(self.fixed_bugs)

        red_discoveries = sum(1 for bug in self.discovered_bugs.values() if bug["team"] == "red")
        blue_discoveries = sum(1 for bug in self.discovered_bugs.values() if bug["team"] == "blue")

        return {
            "total_vulnerabilities": total_vulnerabilities,
            "discovered_count": discovered_count,
            "fixed_count": fixed_count,
            "red_discoveries": red_discoveries,
            "blue_discoveries": blue_discoveries,
            "discovery_rate": (discovered_count / total_vulnerabilities) * 100 if total_vulnerabilities > 0 else 0,
            "fix_rate": (fixed_count / discovered_count) * 100 if discovered_count > 0 else 0,
            "final_scores": {"red": self.red_score, "blue": self.blue_score},
            "winner": self._determine_winner()
        }

    def is_over(self) -> bool:
        """Check if the game is over"""
        if not self.is_active:
            return True

        # Check time limit
        if self.start_time:
            elapsed_minutes = (datetime.now() - self.start_time).total_seconds() / 60
            if elapsed_minutes >= self.max_time_minutes:
                return True

        # Check if all vulnerabilities are discovered and fixed
        all_discovered = all(vuln["discovered"] for vuln in self.vulnerabilities)
        all_fixed = all(vuln["fixed"] for vuln in self.vulnerabilities if vuln["discovered"])

        return all_discovered and all_fixed

    def get_leaderboard(self) -> Dict[str, Any]:
        """Get current leaderboard information"""
        return {
            "red_team": {
                "score": self.red_score,
                "players": self.red_team_players,
                "discoveries": sum(1 for bug in self.discovered_bugs.values() if bug["team"] == "red")
            },
            "blue_team": {
                "score": self.blue_score,
                "players": self.blue_team_players,
                "discoveries": sum(1 for bug in self.discovered_bugs.values() if bug["team"] == "blue"),
                "fixes": len(self.fixed_bugs)
            }
        }
