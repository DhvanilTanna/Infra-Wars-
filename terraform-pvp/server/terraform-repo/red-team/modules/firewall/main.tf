# Firewall Rules Module for Red Team
# This module creates firewall rules for the VPC network

terraform {
  required_version = ">= 1.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 4.0"
    }
  }
}

variable "project_id" {
  description = "The GCP project ID"
  type        = string
}

variable "network_name" {
  description = "Name of the VPC network"
  type        = string
}

variable "network_id" {
  description = "ID of the VPC network"
  type        = string
}

# BUG 3: Firewall rule has conflicting configuration
# Rule name suggests "deny-all" but uses "allow" block
resource "google_compute_firewall" "deny_all_ingress" {
  name    = "deny-all-ingress"
  network = var.network_id
  project = var.project_id

  direction = "INGRESS"
  priority  = 1000

  # BUG: Should be "deny" block for a rule named "deny-all"
  allow {
    protocol = "all"  # BUG: "all" is not a valid protocol
  }

  source_ranges = ["0.0.0.0/0"]
  
  description = "Deny all ingress traffic by default"
}

# Allow SSH access from IAP
resource "google_compute_firewall" "allow_iap_ssh" {
  name    = "allow-iap-ssh"
  network = var.network_id
  project = var.project_id

  direction = "INGRESS"
  priority  = 900

  allow {
    protocol = "tcp"
    ports    = ["22"]
  }

  source_ranges = ["35.235.240.0/20"]  # IAP IP range
  target_tags   = ["ssh-allowed"]
  
  description = "Allow SSH access from Identity-Aware Proxy"
}

# Allow internal communication
resource "google_compute_firewall" "allow_internal" {
  name    = "allow-internal"
  network = var.network_id
  project = var.project_id

  direction = "INGRESS"
  priority  = 800

  allow {
    protocol = "tcp"
    ports    = ["0-65535"]
  }

  allow {
    protocol = "udp"
    ports    = ["0-65535"]
  }

  allow {
    protocol = "icmp"
  }

  source_ranges = ["10.0.0.0/8"]
  
  description = "Allow internal communication within VPC"
}

# Allow HTTPS traffic
resource "google_compute_firewall" "allow_https" {
  name    = "allow-https"
  network = var.network_id
  project = var.project_id

  direction = "INGRESS"
  priority  = 700

  allow {
    protocol = "tcp"
    ports    = ["443"]
  }

  source_ranges = ["0.0.0.0/0"]
  target_tags   = ["https-server"]
  
  description = "Allow HTTPS traffic from internet"
}

# Allow HTTP traffic (for load balancer health checks)
resource "google_compute_firewall" "allow_http" {
  name    = "allow-http"
  network = var.network_id
  project = var.project_id

  direction = "INGRESS"
  priority  = 700  # BUG 4: Same priority as HTTPS rule - will cause conflicts

  allow {
    protocol = "tcp"
    ports    = ["80"]
  }

  source_ranges = ["0.0.0.0/0"]
  target_tags   = ["http-server"]
  
  description = "Allow HTTP traffic for health checks"
}

# Allow Google Cloud health checks
resource "google_compute_firewall" "allow_health_checks" {
  name    = "allow-health-checks"
  network = var.network_id
  project = var.project_id

  direction = "INGRESS"
  priority  = 600

  allow {
    protocol = "tcp"
  }

  source_ranges = [
    "130.211.0.0/22",
    "35.191.0.0/16"
  ]
  
  description = "Allow Google Cloud health checks"
}

# Outputs
output "firewall_rules" {
  description = "List of created firewall rules"
  value = [
    google_compute_firewall.deny_all_ingress.name,
    google_compute_firewall.allow_iap_ssh.name,
    google_compute_firewall.allow_internal.name,
    google_compute_firewall.allow_https.name,
    google_compute_firewall.allow_http.name,
    google_compute_firewall.allow_health_checks.name
  ]
}
