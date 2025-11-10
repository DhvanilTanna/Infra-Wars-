# Cloud KMS Module for Blue Team
# This module creates KMS key rings and keys for encryption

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

variable "location" {
  description = "The location for the KMS key ring"
  type        = string
  default     = "global"
}

variable "key_ring_name" {
  description = "Name of the KMS key ring"
  type        = string
  default     = "main-keyring"
}

variable "keys" {
  description = "List of KMS keys to create"
  type = list(object({
    name            = string
    rotation_period = string
    purpose         = string
  }))
  default = [
    {
      name            = "database-key"
      rotation_period = "7776000s"  # 90 days
      purpose         = "ENCRYPT_DECRYPT"
    },
    {
      name            = "storage-key"
      rotation_period = "7776000s"  # 90 days
      purpose         = "ENCRYPT_DECRYPT"
    }
  ]
}

# Create KMS Key Ring
resource "google_kms_key_ring" "key_ring" {
  name     = var.key_ring_name
  location = var.location
  project  = var.project_id
}

# BUG 8: Missing key_ring reference in key creation
# This will cause the key creation to fail
resource "google_kms_crypto_key" "keys" {
  count = length(var.keys)
  
  name     = var.keys[count.index].name
  # BUG: Missing key_ring reference
  # key_ring = google_kms_key_ring.key_ring.id
  purpose  = var.keys[count.index].purpose

  rotation_period = var.keys[count.index].rotation_period

  version_template {
    algorithm        = "GOOGLE_SYMMETRIC_ENCRYPTION"
    protection_level = "SOFTWARE"  # Should be "HSM" for production
  }

  lifecycle {
    prevent_destroy = true
  }
}

# IAM binding for KMS keys
resource "google_kms_crypto_key_iam_binding" "crypto_key_binding" {
  count = length(var.keys)
  
  crypto_key_id = google_kms_crypto_key.keys[count.index].id
  role          = "roles/cloudkms.cryptoKeyEncrypterDecrypter"

  members = [
    "serviceAccount:${var.project_id}@appspot.gserviceaccount.com",
  ]
}

# Create a separate key for Cloud SQL encryption
resource "google_kms_crypto_key" "cloudsql_key" {
  name     = "cloudsql-encryption-key"
  key_ring = google_kms_key_ring.key_ring.id
  purpose  = "ENCRYPT_DECRYPT"

  rotation_period = "2592000s"  # 30 days

  version_template {
    algorithm        = "GOOGLE_SYMMETRIC_ENCRYPTION"
    protection_level = "HSM"  # Use HSM for database encryption
  }

  lifecycle {
    prevent_destroy = true
  }
}

# IAM binding for Cloud SQL service account
resource "google_kms_crypto_key_iam_binding" "cloudsql_binding" {
  crypto_key_id = google_kms_crypto_key.cloudsql_key.id
  role          = "roles/cloudkms.cryptoKeyEncrypterDecrypter"

  members = [
    "serviceAccount:service-${data.google_project.project.number}@gcp-sa-cloud-sql.iam.gserviceaccount.com",
  ]
}

# Get project data for service account
data "google_project" "project" {
  project_id = var.project_id
}

# Outputs
output "key_ring_id" {
  description = "The ID of the KMS key ring"
  value       = google_kms_key_ring.key_ring.id
}

output "key_ring_name" {
  description = "The name of the KMS key ring"
  value       = google_kms_key_ring.key_ring.name
}

output "key_ids" {
  description = "The IDs of the created KMS keys"
  value       = google_kms_crypto_key.keys[*].id
}

output "cloudsql_key_id" {
  description = "The ID of the Cloud SQL encryption key"
  value       = google_kms_crypto_key.cloudsql_key.id
}
