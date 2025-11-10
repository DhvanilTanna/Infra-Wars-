# Blue Team Main Terraform Configuration
# Root configuration file for Blue Team infrastructure

terraform {
  required_version = ">= 1.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 4.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

# Call organization policies module
module "org_policies" {
  source = "./modules/org_policies"
  
  project_id = var.project_id
}

# Call KMS module  
module "kms" {
  source = "./modules/kms"
  
  project_id = var.project_id
  region     = var.region
}
