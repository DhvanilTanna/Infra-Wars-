# Red Team Main Terraform Configuration
# Root configuration file for Red Team infrastructure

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

# Call firewall module
module "firewall" {
  source = "./modules/firewall"
  
  project_id = var.project_id
  vpc_name   = module.vpc.vpc_name
}

# Call VPC module  
module "vpc" {
  source = "./modules/vpc"
  
  project_id = var.project_id
  region     = var.region
}
