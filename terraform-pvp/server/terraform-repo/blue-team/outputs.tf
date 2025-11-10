# Blue Team Outputs
# Output values from Blue Team infrastructure

output "org_policies" {
  description = "Organization policies created"
  value       = module.org_policies.policies
}

output "kms_keys" {
  description = "KMS keys created"
  value       = module.kms.keys
}

output "project_id" {
  description = "The project ID used"
  value       = var.project_id
}
