# Organization Policies Module for Blue Team
# This module sets up organization-level security policies

terraform {
  required_version = ">= 1.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 4.0"
    }
  }
}

variable "organization_id" {
  description = "The organization ID"
  type        = string
}

variable "folder_id" {
  description = "The folder ID (optional)"
  type        = string
  default     = ""
}

variable "project_id" {
  description = "The project ID (optional)"
  type        = string
  default     = ""
}

locals {
  parent = var.folder_id != "" ? "folders/${var.folder_id}" : (
    var.project_id != "" ? "projects/${var.project_id}" : "organizations/${var.organization_id}"
  )
}

# BUG 5: Invalid constraint syntax - missing "constraints/" prefix
resource "google_org_policy_policy" "restrict_public_ip" {
  name   = "compute.vmExternalIpAccess"  # BUG: Should be "constraints/compute.vmExternalIpAccess"
  parent = local.parent

  spec {
    rules {
      enforce = tru  # BUG 6: Typo - should be "true"
    }
  }
}

# Restrict public storage buckets
resource "google_org_policy_policy" "restrict_public_storage" {
  name   = "constraints/storage.publicAccessPrevention"
  parent = local.parent

  spec {
    rules {
      enforce = true
    }
  }
}

# Restrict VM serial port access
resource "google_org_policy_policy" "restrict_serial_port" {
  name   = "constraints/compute.disableSerialPortAccess"
  parent = local.parent

  spec {
    rules {
      enforce = true
    }
  }
}

# Restrict default service account usage
resource "google_org_policy_policy" "restrict_default_sa" {
  name   = "constraints/iam.automaticIamGrantsForDefaultServiceAccounts"
  parent = local.parent

  spec {
    rules {
      enforce = true
    }
  }
}

# Require OS Login
resource "google_org_policy_policy" "require_os_login" {
  name   = "constraints/compute.requireOsLogin"
  parent = local.parent

  spec {
    rules {
      enforce = true
    }
  }
}

# Restrict shared VPC subnetwork usage
resource "google_org_policy_policy" "restrict_shared_vpc_subnets" {
  name   = "constraints/compute.restrictSharedVpcSubnetworks"
  parent = local.parent

  spec {
    rules {
      allow_all = "FALSE"  # BUG 7: Should be boolean false, not string "FALSE"
    }
  }
}

# Restrict VM IP forwarding
resource "google_org_policy_policy" "restrict_ip_forwarding" {
  name   = "constraints/compute.vmCanIpForward"
  parent = local.parent

  spec {
    rules {
      deny_all = true
    }
  }
}

# Restrict uniform bucket-level access
resource "google_org_policy_policy" "require_uniform_bucket_access" {
  name   = "constraints/storage.uniformBucketLevelAccess"
  parent = local.parent

  spec {
    rules {
      enforce = true
    }
  }
}

# Outputs
output "applied_policies" {
  description = "List of applied organization policies"
  value = [
    google_org_policy_policy.restrict_public_ip.name,
    google_org_policy_policy.restrict_public_storage.name,
    google_org_policy_policy.restrict_serial_port.name,
    google_org_policy_policy.restrict_default_sa.name,
    google_org_policy_policy.require_os_login.name,
    google_org_policy_policy.restrict_shared_vpc_subnets.name,
    google_org_policy_policy.restrict_ip_forwarding.name,
    google_org_policy_policy.require_uniform_bucket_access.name
  ]
}
