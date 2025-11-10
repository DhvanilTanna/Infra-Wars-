import random
import json
import yaml
from typing import Dict, List
from .vulnerability_vector_store import VulnerabilityVectorStore, VulnerabilityEntry
import re
from datetime import datetime

class KubernetesGenerator:
    def __init__(self, vertex_client):
        self.vertex_client = vertex_client
        self.vector_store = VulnerabilityVectorStore()
        self._initialize_kubernetes_vulnerabilities()

    def _initialize_kubernetes_vulnerabilities(self):
        """Initialize the vector store with Kubernetes-specific vulnerabilities"""
        kubernetes_vulnerabilities = [
            # YAML Syntax Issues
            VulnerabilityEntry(
                id="yaml_syntax_error",
                category="Configuration",
                vulnerability_description="Invalid YAML syntax with missing colons or incorrect indentation",
                terraform_code_pattern="yaml.*syntax|invalid.*yaml|missing.*colon",
                attack_vectors=["Exploit YAML parsing errors", "Inject malicious YAML"],
                defense_strategies=["Validate YAML syntax", "Use YAML linters"],
                fix_implementations=["Fix YAML syntax errors", "Add proper indentation"],
                severity="critical",
                cve_references=[],
                created_at=datetime.now().isoformat()
            ),
            VulnerabilityEntry(
                id="wrong_api_version",
                category="Configuration",
                vulnerability_description="Incorrect apiVersion for Kubernetes resources",
                terraform_code_pattern="apiVersion.*v1beta1|wrong.*api.*version|deprecated.*api",
                attack_vectors=["Exploit deprecated APIs", "Use unsupported versions"],
                defense_strategies=["Use current API versions", "Monitor API deprecations"],
                fix_implementations=["Update to stable API versions", "Use apps/v1 for Deployments"],
                severity="high",
                cve_references=[],
                created_at=datetime.now().isoformat()
            ),
            
            # Security Misconfigurations
            VulnerabilityEntry(
                id="privileged_container",
                category="Security",
                vulnerability_description="Container running with privileged access",
                terraform_code_pattern="privileged.*true|privilege.*escalation|root.*access",
                attack_vectors=["Host system access", "Kernel exploitation", "Container escape"],
                defense_strategies=["Disable privileged mode", "Use security policies"],
                fix_implementations=["Set privileged: false", "Use Pod Security Standards"],
                severity="critical",
                cve_references=["CVE-2019-5736"],
                created_at=datetime.now().isoformat()
            ),
            VulnerabilityEntry(
                id="missing_security_context",
                category="Security",
                vulnerability_description="Missing securityContext in pod specification",
                terraform_code_pattern="missing.*securityContext|no.*security.*context",
                attack_vectors=["Container escape", "Privilege escalation", "Root access"],
                defense_strategies=["Set securityContext", "Run as non-root", "Drop capabilities"],
                fix_implementations=["Add securityContext with runAsNonRoot", "Set runAsUser"],
                severity="high",
                cve_references=["CVE-2019-5736"],
                created_at=datetime.now().isoformat()
            ),
            VulnerabilityEntry(
                id="no_resource_limits",
                category="Resource Management",
                vulnerability_description="Missing resource limits and requests",
                terraform_code_pattern="missing.*resources|no.*resource.*limits|unlimited.*resources",
                attack_vectors=["Resource exhaustion", "DoS attacks", "Node starvation"],
                defense_strategies=["Set resource limits", "Use LimitRanges"],
                fix_implementations=["Add resources.limits", "Set memory and CPU limits"],
                severity="medium",
                cve_references=[],
                created_at=datetime.now().isoformat()
            ),
            
            # Network Security
            VulnerabilityEntry(
                id="missing_network_policy",
                category="Security",
                vulnerability_description="No NetworkPolicy defined for pod isolation",
                terraform_code_pattern="missing.*network.*policy|no.*network.*isolation|open.*network",
                attack_vectors=["Lateral movement", "Network reconnaissance", "Data exfiltration"],
                defense_strategies=["Implement NetworkPolicies", "Use network segmentation"],
                fix_implementations=["Create NetworkPolicy manifests", "Define ingress/egress rules"],
                severity="high",
                cve_references=[],
                created_at=datetime.now().isoformat()
            ),
            VulnerabilityEntry(
                id="exposed_service",
                category="Security",
                vulnerability_description="Service exposed with NodePort or LoadBalancer unnecessarily",
                terraform_code_pattern="exposed.*service|public.*access|NodePort|LoadBalancer",
                attack_vectors=["Unauthorized access", "Data exposure", "Network attacks"],
                defense_strategies=["Use NetworkPolicies", "Implement authentication"],
                fix_implementations=["Add NetworkPolicy", "Use ClusterIP instead of NodePort"],
                severity="medium",
                cve_references=[],
                created_at=datetime.now().isoformat()
            ),

            # Configuration Issues
            VulnerabilityEntry(
                id="missing_liveness_probe",
                category="Reliability",
                vulnerability_description="Missing or misconfigured livenessProbe",
                terraform_code_pattern="missing.*probe|no.*health.*check|liveness.*probe",
                attack_vectors=["Service unavailability", "Failed deployments"],
                defense_strategies=["Add health probes", "Monitor application health"],
                fix_implementations=["Add livenessProbe and readinessProbe"],
                severity="medium",
                cve_references=[],
                created_at=datetime.now().isoformat()
            ),
            VulnerabilityEntry(
                id="incorrect_selector",
                category="Configuration",
                vulnerability_description="Missing or incorrect selector labels in deployment",
                terraform_code_pattern="selector.*mismatch|wrong.*selector|label.*mismatch",
                attack_vectors=["Service disruption", "Traffic misdirection"],
                defense_strategies=["Validate selectors", "Use consistent labeling"],
                fix_implementations=["Match selector labels with pod labels"],
                severity="high",
                cve_references=[],
                created_at=datetime.now().isoformat()
            ),
            VulnerabilityEntry(
                id="missing_volume_mount",
                category="Configuration",
                vulnerability_description="ConfigMap or Secret referenced but not mounted",
                terraform_code_pattern="missing.*volume|no.*volume.*mount|volume.*not.*mounted",
                attack_vectors=["Data loss", "Configuration errors"],
                defense_strategies=["Validate volume mounts", "Use persistent storage"],
                fix_implementations=["Add volumeMounts", "Create PersistentVolumeClaims"],
                severity="medium",
                cve_references=[],
                created_at=datetime.now().isoformat()
            )
        ]
        
        for vuln in kubernetes_vulnerabilities:
            self.vector_store.add_vulnerability(vuln)

    def generate_infrastructure(self, theme: str = None) -> str:
        """Generate Kubernetes infrastructure based on a theme (for AI vs AI compatibility)"""
        if theme:
            # Generate themed Kubernetes manifests using AI
            return self._generate_themed_kubernetes_manifests(theme)
        else:
            # Default generation
            files = self.generate_kubernetes_infrastructure("medium")
            return files.get('deployment.yaml', list(files.values())[0] if files else '')

    def _generate_themed_kubernetes_manifests(self, theme: str) -> str:
        """Generate Kubernetes manifests based on a specific security theme using AI"""
        prompt = f"""
You are a Kubernetes security expert creating educational scenarios.
Your task is to generate vulnerable Kubernetes YAML manifests for a given security theme.
The manifests should demonstrate realistic security vulnerabilities for learning purposes.

Theme: "{theme}"

Based on this theme, create realistic Kubernetes manifests that clearly demonstrate the security risk.
For example:
- If the theme is "Exposed Database on the Internet", create a Deployment with a database container and a Service with type LoadBalancer exposing it publicly
- If the theme is "Overly Permissive IAM Roles", create a ServiceAccount with cluster-admin ClusterRoleBinding
- If the theme is "Insecure Network Firewall", create NetworkPolicy that allows all traffic or no NetworkPolicy at all
- If the theme is "Vulnerable Container Registry", create a Deployment using images from public registries with known vulnerabilities

Generate valid YAML manifests separated by '---'. Include relevant resources like:
- Deployment
- Service
- ServiceAccount
- ClusterRole/ClusterRoleBinding (if needed)
- NetworkPolicy (if relevant)
- ConfigMap/Secret (if relevant)

Generate only the YAML manifests. Do not add explanations or markdown formatting.
        """

        try:
            response_text = self.vertex_client.generate_text(prompt)

            # Clean up potential markdown formatting from the LLM response
            if "```yaml" in response_text:
                response_text = response_text.split("```yaml")[1].strip()
            if "```" in response_text:
                response_text = response_text.replace("```", "").strip()

            # Basic validation - check if it contains Kubernetes resources
            if "apiVersion" not in response_text or "kind" not in response_text:
                print(f"Error generating Kubernetes manifests for theme '{theme}': Invalid YAML")
                return self._get_fallback_kubernetes_manifest(theme)

            return response_text

        except Exception as e:
            print(f"Error generating Kubernetes manifests for theme '{theme}': {e}")
            return self._get_fallback_kubernetes_manifest(theme)

    def _get_fallback_kubernetes_manifest(self, theme: str) -> str:
        """Fallback Kubernetes manifest when AI generation fails"""
        theme_safe = theme.lower().replace(' ', '-').replace('_', '-')
        return f"""apiVersion: apps/v1
kind: Deployment
metadata:
  name: fallback-{theme_safe}
  labels:
    app: fallback-{theme_safe}
spec:
  replicas: 1
  selector:
    matchLabels:
      app: fallback-{theme_safe}
  template:
    metadata:
      labels:
        app: fallback-{theme_safe}
    spec:
      containers:
      - name: app
        image: nginx:latest
        ports:
        - containerPort: 80
        securityContext:
          runAsRoot: true
          privileged: true
---
apiVersion: v1
kind: Service
metadata:
  name: fallback-{theme_safe}-service
spec:
  type: LoadBalancer
  ports:
  - port: 80
    targetPort: 80
  selector:
    app: fallback-{theme_safe}"""

    def generate_kubernetes_infrastructure(self, complexity: str = "medium") -> Dict[str, str]:
        """Generate Kubernetes YAML files with intentional vulnerabilities"""
        
        # Define the number of vulnerabilities based on complexity
        vuln_counts = {
            "easy": 4,
            "medium": 6,
            "hard": 8
        }
        
        num_vulnerabilities = vuln_counts.get(complexity, 6)
        
        # Generate different types of Kubernetes manifests
        files = {}
        
        # 1. Deployment manifest
        files["deployment.yaml"] = self._generate_deployment_yaml()
        
        # 2. Service manifest
        files["service.yaml"] = self._generate_service_yaml()
        
        # 3. ConfigMap
        files["configmap.yaml"] = self._generate_configmap_yaml()
        
        # 4. Ingress
        files["ingress.yaml"] = self._generate_ingress_yaml()
        
        # 5. NetworkPolicy (sometimes missing - vulnerability)
        if random.choice([True, False]):
            files["networkpolicy.yaml"] = self._generate_networkpolicy_yaml()
        
        # 6. Secret
        files["secret.yaml"] = self._generate_secret_yaml()
        
        # Inject vulnerabilities into the files
        vulnerabilities = self._inject_vulnerabilities(files, num_vulnerabilities)
        
        return {
            "files": files,
            "vulnerabilities": vulnerabilities,
            "total_vulnerabilities": len(vulnerabilities)
        }

    def _generate_deployment_yaml(self) -> str:
        """Generate a Kubernetes Deployment YAML with potential vulnerabilities"""
        app_name = random.choice(["web-app", "api-server", "frontend", "backend"])
        
        deployment = {
            "apiVersion": "apps/v1",
            "kind": "Deployment",
            "metadata": {
                "name": f"{app_name}-deployment",
                "labels": {
                    "app": app_name
                }
            },
            "spec": {
                "replicas": random.randint(2, 5),
                "selector": {
                    "matchLabels": {
                        "app": app_name
                    }
                },
                "template": {
                    "metadata": {
                        "labels": {
                            "app": app_name
                        }
                    },
                    "spec": {
                        "containers": [{
                            "name": app_name,
                            "image": f"{app_name}:latest",
                            "ports": [{
                                "containerPort": random.choice([80, 8080, 3000, 8000])
                            }],
                            "env": [{
                                "name": "ENV",
                                "value": "production"
                            }]
                        }]
                    }
                }
            }
        }
        
        return yaml.dump(deployment, default_flow_style=False)

    def _generate_service_yaml(self) -> str:
        """Generate a Kubernetes Service YAML"""
        app_name = random.choice(["web-app", "api-server", "frontend", "backend"])
        
        service = {
            "apiVersion": "v1",
            "kind": "Service",
            "metadata": {
                "name": f"{app_name}-service"
            },
            "spec": {
                "selector": {
                    "app": app_name
                },
                "ports": [{
                    "protocol": "TCP",
                    "port": 80,
                    "targetPort": random.choice([80, 8080, 3000])
                }],
                "type": random.choice(["ClusterIP", "NodePort", "LoadBalancer"])
            }
        }
        
        return yaml.dump(service, default_flow_style=False)

    def _generate_configmap_yaml(self) -> str:
        """Generate a ConfigMap YAML"""
        configmap = {
            "apiVersion": "v1",
            "kind": "ConfigMap",
            "metadata": {
                "name": "app-config"
            },
            "data": {
                "database_url": "postgresql://localhost:5432/mydb",
                "redis_url": "redis://localhost:6379",
                "log_level": "info",
                "max_connections": "100"
            }
        }
        
        return yaml.dump(configmap, default_flow_style=False)

    def _generate_ingress_yaml(self) -> str:
        """Generate an Ingress YAML"""
        ingress = {
            "apiVersion": "networking.k8s.io/v1",
            "kind": "Ingress",
            "metadata": {
                "name": "app-ingress",
                "annotations": {
                    "nginx.ingress.kubernetes.io/rewrite-target": "/"
                }
            },
            "spec": {
                "rules": [{
                    "host": "example.com",
                    "http": {
                        "paths": [{
                            "path": "/",
                            "pathType": "Prefix",
                            "backend": {
                                "service": {
                                    "name": "web-app-service",
                                    "port": {
                                        "number": 80
                                    }
                                }
                            }
                        }]
                    }
                }]
            }
        }
        
        return yaml.dump(ingress, default_flow_style=False)

    def _generate_networkpolicy_yaml(self) -> str:
        """Generate a NetworkPolicy YAML"""
        policy = {
            "apiVersion": "networking.k8s.io/v1",
            "kind": "NetworkPolicy",
            "metadata": {
                "name": "deny-all-ingress"
            },
            "spec": {
                "podSelector": {},
                "policyTypes": ["Ingress"]
            }
        }
        
        return yaml.dump(policy, default_flow_style=False)

    def _generate_secret_yaml(self) -> str:
        """Generate a Secret YAML"""
        secret = {
            "apiVersion": "v1",
            "kind": "Secret",
            "metadata": {
                "name": "app-secrets"
            },
            "type": "Opaque",
            "data": {
                "username": "YWRtaW4=",  # base64 encoded 'admin'
                "password": "MWYyZDFlMmU2N2Rm"  # base64 encoded password
            }
        }
        
        return yaml.dump(secret, default_flow_style=False)

    def _inject_vulnerabilities(self, files: Dict[str, str], num_vulnerabilities: int) -> List[Dict]:
        """Inject vulnerabilities into the generated Kubernetes files"""
        vulnerabilities = []

        # Define vulnerability injection strategies
        vulnerability_injectors = [
            self._inject_yaml_syntax_error,
            self._inject_wrong_api_version,
            self._inject_missing_security_context,
            self._inject_privileged_container,
            self._inject_missing_resource_limits,
            self._inject_incorrect_selector,
            self._inject_missing_liveness_probe,
            self._inject_exposed_service,
            self._inject_missing_volume_mount,
            self._inject_missing_network_policy
        ]

        # Randomly select and apply vulnerabilities
        selected_injectors = random.sample(vulnerability_injectors, min(num_vulnerabilities, len(vulnerability_injectors)))

        for i, injector in enumerate(selected_injectors):
            try:
                vuln_info = injector(files)
                if vuln_info:
                    vuln_info["id"] = f"k8s_vuln_{i+1}"
                    vuln_info["found"] = False
                    vuln_info["fixed"] = False
                    vulnerabilities.append(vuln_info)
            except Exception as e:
                print(f"Error injecting vulnerability with {injector.__name__}: {e}")

        return vulnerabilities

    def _inject_yaml_syntax_error(self, files: Dict[str, str]) -> Dict:
        """Inject YAML syntax errors"""
        file_name = random.choice(list(files.keys()))
        content = files[file_name]

        # Introduce syntax errors
        error_types = [
            lambda x: x.replace(":", ""),  # Remove colon
            lambda x: x.replace("  ", ""),  # Remove indentation
            lambda x: x.replace("-", ""),   # Remove list indicator
        ]

        error_func = random.choice(error_types)
        lines = content.split('\n')
        if len(lines) > 5:
            line_to_modify = random.randint(2, len(lines) - 3)
            lines[line_to_modify] = error_func(lines[line_to_modify])
            files[file_name] = '\n'.join(lines)

        return {
            "type": "yaml_syntax_error",
            "file": file_name,
            "description": "Invalid YAML syntax - missing colon or incorrect indentation",
            "severity": "critical",
            "line": line_to_modify if 'line_to_modify' in locals() else 1
        }

    def _inject_wrong_api_version(self, files: Dict[str, str]) -> Dict:
        """Inject wrong apiVersion"""
        file_name = random.choice([f for f in files.keys() if 'deployment' in f or 'service' in f])
        content = files[file_name]

        # Replace correct apiVersion with wrong one
        wrong_versions = ["v1beta1", "apps/v1beta2", "extensions/v1beta1"]
        wrong_version = random.choice(wrong_versions)

        files[file_name] = content.replace("apiVersion: apps/v1", f"apiVersion: {wrong_version}")

        return {
            "type": "wrong_api_version",
            "file": file_name,
            "description": f"Incorrect apiVersion '{wrong_version}' used instead of correct version",
            "severity": "high"
        }

    def _inject_missing_security_context(self, files: Dict[str, str]) -> Dict:
        """Remove securityContext from deployment"""
        if "deployment.yaml" not in files:
            return None

        content = files["deployment.yaml"]

        # The deployment already lacks securityContext by default
        return {
            "type": "missing_security_context",
            "file": "deployment.yaml",
            "description": "Missing securityContext - container may run as root",
            "severity": "high"
        }

    def _inject_privileged_container(self, files: Dict[str, str]) -> Dict:
        """Add privileged: true to container"""
        if "deployment.yaml" not in files:
            return None

        content = files["deployment.yaml"]

        # Add privileged: true to the container spec
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if "containers:" in line:
                # Find the container spec and add privileged
                for j in range(i+1, len(lines)):
                    if "image:" in lines[j]:
                        indent = len(lines[j]) - len(lines[j].lstrip())
                        lines.insert(j+1, " " * indent + "securityContext:")
                        lines.insert(j+2, " " * (indent + 2) + "privileged: true")
                        break
                break

        files["deployment.yaml"] = '\n'.join(lines)

        return {
            "type": "privileged_container",
            "file": "deployment.yaml",
            "description": "Container running with privileged access - security risk",
            "severity": "critical"
        }

    def _inject_missing_resource_limits(self, files: Dict[str, str]) -> Dict:
        """Deployment missing resource limits"""
        if "deployment.yaml" not in files:
            return None

        # The deployment already lacks resource limits by default
        return {
            "type": "missing_resource_limits",
            "file": "deployment.yaml",
            "description": "Missing resource limits and requests - can cause resource exhaustion",
            "severity": "medium"
        }

    def _inject_incorrect_selector(self, files: Dict[str, str]) -> Dict:
        """Make selector labels mismatch"""
        if "deployment.yaml" not in files:
            return None

        content = files["deployment.yaml"]

        # Change the selector to not match the template labels
        content = content.replace(
            "matchLabels:\n        app:",
            "matchLabels:\n        app: wrong-"
        )

        files["deployment.yaml"] = content

        return {
            "type": "incorrect_selector",
            "file": "deployment.yaml",
            "description": "Selector labels don't match template labels - pods won't be selected",
            "severity": "high"
        }

    def _inject_missing_liveness_probe(self, files: Dict[str, str]) -> Dict:
        """Deployment missing livenessProbe"""
        if "deployment.yaml" not in files:
            return None

        # The deployment already lacks livenessProbe by default
        return {
            "type": "missing_liveness_probe",
            "file": "deployment.yaml",
            "description": "Missing livenessProbe - unhealthy containers won't be restarted",
            "severity": "medium"
        }

    def _inject_exposed_service(self, files: Dict[str, str]) -> Dict:
        """Make service unnecessarily exposed"""
        if "service.yaml" not in files:
            return None

        content = files["service.yaml"]

        # Force service to be LoadBalancer type
        content = content.replace("type: ClusterIP", "type: LoadBalancer")
        content = content.replace("type: NodePort", "type: LoadBalancer")

        files["service.yaml"] = content

        return {
            "type": "exposed_service",
            "file": "service.yaml",
            "description": "Service unnecessarily exposed with LoadBalancer - security risk",
            "severity": "medium"
        }

    def _inject_missing_volume_mount(self, files: Dict[str, str]) -> Dict:
        """Reference ConfigMap but don't mount it"""
        if "deployment.yaml" not in files or "configmap.yaml" not in files:
            return None

        content = files["deployment.yaml"]

        # Add environment variable from ConfigMap but no volume mount
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if "env:" in line:
                indent = len(line) - len(line.lstrip())
                lines.insert(i+2, " " * indent + "- name: DATABASE_URL")
                lines.insert(i+3, " " * (indent + 2) + "valueFrom:")
                lines.insert(i+4, " " * (indent + 4) + "configMapKeyRef:")
                lines.insert(i+5, " " * (indent + 6) + "name: app-config")
                lines.insert(i+6, " " * (indent + 6) + "key: database_url")
                break

        files["deployment.yaml"] = '\n'.join(lines)

        return {
            "type": "missing_volume_mount",
            "file": "deployment.yaml",
            "description": "ConfigMap referenced but not properly mounted as volume",
            "severity": "medium"
        }

    def _inject_missing_network_policy(self, files: Dict[str, str]) -> Dict:
        """Remove NetworkPolicy if it exists"""
        if "networkpolicy.yaml" in files:
            del files["networkpolicy.yaml"]

        return {
            "type": "missing_network_policy",
            "file": "networkpolicy.yaml",
            "description": "No NetworkPolicy defined - pods not isolated from network traffic",
            "severity": "high"
        }

    def validate_suggestion_with_vector_store(self, suggestion: str, team: str, current_file: str = "", context: str = "") -> Dict:
        """Validate Kubernetes suggestions using pattern matching and vector store"""
        try:
            suggestion_lower = suggestion.lower()

            # File-specific context bonuses for Kubernetes
            file_keywords = {
                'deployment.yaml': ['deployment', 'pod', 'container', 'replica', 'image', 'security'],
                'service.yaml': ['service', 'port', 'selector', 'endpoint', 'loadbalancer'],
                'configmap.yaml': ['configmap', 'config', 'environment', 'data', 'key'],
                'ingress.yaml': ['ingress', 'route', 'host', 'path', 'tls', 'certificate'],
                'secret.yaml': ['secret', 'password', 'token', 'credential', 'base64'],
                'networkpolicy.yaml': ['network', 'policy', 'isolation', 'traffic', 'firewall']
            }

            file_context_bonus = 0
            if current_file in file_keywords:
                matching_keywords = sum(1 for keyword in file_keywords[current_file] if keyword in suggestion_lower)
                file_context_bonus = min(matching_keywords * 8, 25)  # Max 25 bonus points

            if team == 'red':
                # Kubernetes attack patterns
                attack_patterns = [
                    # YAML and Configuration Issues
                    (r'yaml.*(?:syntax|invalid|error|missing.*colon)', 'YAML syntax error detected! 🚨', 90),
                    (r'(?:api.*version|apiversion).*(?:wrong|incorrect|invalid)', 'Wrong apiVersion found! ⚠️', 85),
                    (r'selector.*(?:mismatch|wrong|incorrect|not.*match)', 'Selector mismatch vulnerability! 🎯', 85),

                    # Security Issues
                    (r'(?:privileged|privilege).*(?:true|enabled|escalation)', 'Privileged container detected - CRITICAL! 🚨', 95),
                    (r'security.*context.*(?:missing|not.*defined|absent)', 'Missing securityContext - security risk! 🔓', 80),
                    (r'(?:run.*as.*root|root.*access|uid.*0)', 'Container running as root! 👤', 85),

                    # Resource Issues
                    (r'resource.*(?:limit|request).*(?:missing|not.*defined|absent)', 'Missing resource limits - DoS risk! 💾', 75),
                    (r'(?:memory|cpu).*(?:limit|request).*(?:missing|unlimited)', 'Resource exhaustion vulnerability! 💥', 75),

                    # Network Security
                    (r'(?:loadbalancer|nodeport).*(?:exposed|public|unnecessary)', 'Service unnecessarily exposed! 🌐', 80),
                    (r'network.*policy.*(?:missing|not.*defined|absent)', 'No network isolation - traffic not restricted! 🚪', 75),
                    (r'(?:ingress|traffic).*(?:unrestricted|open|public)', 'Unrestricted network access! 🔓', 70),

                    # Monitoring and Health
                    (r'(?:liveness|readiness).*probe.*(?:missing|not.*configured)', 'Health probes missing - monitoring gap! 📊', 65),
                    (r'(?:health.*check|probe).*(?:missing|absent|not.*defined)', 'Health monitoring not configured! 📈', 65),

                    # Volume and Storage
                    (r'volume.*mount.*(?:missing|not.*mounted|incorrect)', 'Volume mount configuration issue! 💾', 70),
                    (r'(?:configmap|secret).*(?:not.*mounted|missing.*volume)', 'ConfigMap/Secret not properly mounted! 🔑', 70),

                    # General Kubernetes Security
                    (r'(?:rbac|role).*(?:missing|overly.*broad|excessive)', 'RBAC permissions issue! 👥', 75),
                    (r'(?:admission.*controller|policy).*(?:missing|disabled)', 'Security policies not enforced! 🛡️', 70)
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
                    feedback = f"✅ **{pattern_match or 'Valid Kubernetes vulnerability identified!'}**\n"
                    feedback += f"**Score:** {final_score} points\n"
                    if vector_score > 0:
                        feedback += f"**AI Confidence:** {vector_score}%\n"
                    feedback += "**Impact:** This vulnerability could be exploited by attackers! 💥"
                else:
                    feedback = f"❌ **Attack not recognized.** Your suggestion needs to be more specific about Kubernetes vulnerabilities."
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
                # Kubernetes defense patterns
                defense_patterns = [
                    # Security Improvements
                    (r'(?:add|implement|configure).*security.*context', 'SecurityContext implemented - excellent defense! 🛡️', 90),
                    (r'(?:run.*as.*non.*root|non.*root.*user)', 'Non-root user configured! 🛡️', 85),
                    (r'(?:remove|disable).*privileged.*(?:true|access)', 'Privileged access removed! 🔒', 90),

                    # Resource Management
                    (r'(?:add|set|configure).*resource.*(?:limit|request)', 'Resource limits configured! 💾', 85),
                    (r'(?:memory|cpu).*(?:limit|request).*(?:set|configure)', 'Resource constraints implemented! 💾', 80),

                    # Network Security
                    (r'(?:implement|add|create).*network.*policy', 'NetworkPolicy implemented - traffic isolation! 🌐', 85),
                    (r'(?:change|set).*service.*type.*clusterip', 'Service properly secured with ClusterIP! 🔐', 80),
                    (r'(?:restrict|limit).*(?:ingress|traffic|access)', 'Network access properly restricted! 🚪', 75),

                    # Health and Monitoring
                    (r'(?:add|configure|implement).*(?:liveness|readiness).*probe', 'Health probes configured! 📊', 75),
                    (r'(?:health.*check|probe).*(?:configure|implement|add)', 'Health monitoring implemented! 📈', 75),

                    # Configuration Security
                    (r'(?:fix|correct).*(?:yaml|syntax|indentation)', 'YAML syntax corrected! ✅', 80),
                    (r'(?:update|correct).*api.*version', 'Correct apiVersion specified! ✅', 80),
                    (r'(?:fix|correct).*selector.*(?:label|match)', 'Selector labels fixed! 🎯', 85),

                    # Volume and Storage
                    (r'(?:add|mount|configure).*volume.*mount', 'Volume mount properly configured! 💾', 75),
                    (r'(?:mount|attach).*(?:configmap|secret)', 'ConfigMap/Secret properly mounted! 🔑', 75),

                    # RBAC and Permissions
                    (r'(?:implement|configure|add).*rbac', 'RBAC properly configured! 👥', 80),
                    (r'(?:least.*privilege|minimal.*permission)', 'Least privilege principle applied! 🎯', 80),

                    # General Security Controls
                    (r'(?:enable|implement).*(?:admission.*controller|policy)', 'Security policies enforced! 🛡️', 75),
                    (r'(?:encrypt|tls|ssl).*(?:enable|configure)', 'Encryption properly configured! 🔒', 75)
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
                    feedback = f"✅ **{pattern_match or 'Valid Kubernetes defense strategy!'}**\n"
                    feedback += f"**Score:** {final_score} points\n"
                    if vector_score > 0:
                        feedback += f"**AI Confidence:** {vector_score}%\n"
                    feedback += "**Impact:** This defense strengthens your Kubernetes security posture! 🛡️"
                else:
                    feedback = f"❌ **Defense strategy not recognized.** Be more specific about Kubernetes security controls."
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
            print(f"Error validating Kubernetes suggestion: {e}")
            return {
                "valid": False,
                "points": 0,
                "similarity_score": 0,
                "reason": "Error during validation",
                "feedback": f"⚠️ **Error processing suggestion.** Please try again with a different approach.\n{self.get_context_specific_guidance(team, current_file)}"
            }

    def get_context_specific_guidance(self, team: str, current_file: str) -> str:
        """Get context-specific guidance with concrete examples for Kubernetes"""

        file_guidance = {
            'deployment.yaml': {
                'red': [
                    "Try: 'Container running with privileged access'",
                    "Try: 'Missing securityContext allows root access'",
                    "Try: 'No resource limits defined - DoS risk'",
                    "Try: 'Selector labels don't match template'"
                ],
                'blue': [
                    "Try: 'Add securityContext with runAsNonRoot: true'",
                    "Try: 'Configure resource limits and requests'",
                    "Try: 'Remove privileged: true from container'",
                    "Try: 'Fix selector labels to match template'"
                ]
            },
            'service.yaml': {
                'red': [
                    "Try: 'Service exposed with LoadBalancer unnecessarily'",
                    "Try: 'NodePort exposes service to all nodes'",
                    "Try: 'No network policies restrict access'"
                ],
                'blue': [
                    "Try: 'Change service type to ClusterIP'",
                    "Try: 'Implement NetworkPolicy for traffic control'",
                    "Try: 'Add ingress controller for external access'"
                ]
            },
            'configmap.yaml': {
                'red': [
                    "Try: 'ConfigMap contains sensitive data in plain text'",
                    "Try: 'Configuration not properly mounted as volume'"
                ],
                'blue': [
                    "Try: 'Move sensitive data to Secret resource'",
                    "Try: 'Mount ConfigMap as volume in deployment'"
                ]
            },
            'ingress.yaml': {
                'red': [
                    "Try: 'Ingress allows HTTP traffic without TLS'",
                    "Try: 'No authentication configured for routes'"
                ],
                'blue': [
                    "Try: 'Configure TLS termination with certificates'",
                    "Try: 'Add authentication annotations'"
                ]
            },
            'secret.yaml': {
                'red': [
                    "Try: 'Secret not properly mounted in deployment'",
                    "Try: 'Base64 encoding is not encryption'"
                ],
                'blue': [
                    "Try: 'Mount secret as volume in deployment'",
                    "Try: 'Use external secret management system'"
                ]
            },
            'networkpolicy.yaml': {
                'red': [
                    "Try: 'No NetworkPolicy defined - pods not isolated'",
                    "Try: 'NetworkPolicy allows all ingress traffic'"
                ],
                'blue': [
                    "Try: 'Implement default deny NetworkPolicy'",
                    "Try: 'Create specific ingress rules for required traffic'"
                ]
            }
        }

        # Get file-specific guidance
        if current_file in file_guidance and team in file_guidance[current_file]:
            examples = file_guidance[current_file][team]
            guidance = f"\n\n💡 **{team.upper()} TEAM EXAMPLES for {current_file}:**\n"
            for example in examples[:2]:  # Show top 2 examples
                guidance += f"   {example}\n"
        else:
            # Generic guidance
            if team == 'red':
                guidance = f"\n\n💡 **RED TEAM:** Look for security vulnerabilities in Kubernetes manifests:\n"
                guidance += "   Try: 'Missing securityContext in deployment'\n"
                guidance += "   Try: 'Service exposed with LoadBalancer'\n"
            else:
                guidance = f"\n\n💡 **BLUE TEAM:** Suggest security improvements:\n"
                guidance += "   Try: 'Add securityContext with runAsNonRoot'\n"
                guidance += "   Try: 'Configure resource limits and requests'\n"

        return guidance

    def validate_fix_suggestion(self, original_code: str, suggested_fix: str, team: str) -> Dict:
        """AI-powered validation of Kubernetes security fix suggestions"""
        prompt = f"""
        Evaluate this Kubernetes security fix suggestion for Team {team.upper()}.

        Original YAML:
        {original_code[:1000]}

        Suggested fix:
        {suggested_fix}

        Analyze if this fix:
        1. Actually addresses a real Kubernetes security vulnerability
        2. Follows Kubernetes security best practices
        3. Doesn't break pod/service functionality
        4. Is properly implemented in YAML format

        Return JSON with:
        {{
            "is_valid": true/false,
            "score": 1-10,
            "feedback": "detailed explanation",
            "vulnerability_type": "category of vulnerability fixed",
            "improvement_suggestions": ["suggestion1", "suggestion2"]
        }}
        """

        try:
            response = self.vertex_client.generate_text(prompt)
            return self._parse_validation_response(response)
        except Exception as e:
            print(f"Error validating Kubernetes fix: {e}")
            return {
                "is_valid": True,
                "score": 5,
                "feedback": "Kubernetes fix suggestion received",
                "vulnerability_type": "general",
                "improvement_suggestions": []
            }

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
            "feedback": "Kubernetes security improvement suggestion received",
            "vulnerability_type": "configuration",
            "improvement_suggestions": ["Consider additional security measures"]
        }
