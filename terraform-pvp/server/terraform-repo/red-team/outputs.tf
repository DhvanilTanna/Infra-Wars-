# Red Team Outputs
# Output values from Red Team infrastructure

output "vpc_id" {
  description = "The ID of the VPC"
  value       = module.vpc.vpc_id
}

output "vpc_name" {
  description = "The name of the VPC"
  value       = module.vpc.vpc_name
}

output "firewall_rules" {
  description = "List of firewall rules created"
  value       = module.firewall.firewall_rules
}

output "project_id" {
  description = "The project ID used"
  value       = var.project_id
}
