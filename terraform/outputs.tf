output "network_id" {
  description = "ID of the created Docker network"
  value       = docker_network.app_network.id
}

output "container_name" {
  description = "Name of the deployed Docker container"
  value       = docker_container.student_app.name
}

output "container_id" {
  description = "ID of the deployed Docker container"
  value       = docker_container.student_app.id
}

output "app_url" {
  description = "Local URL to access the Terraform-provisioned app"
  value       = "http://localhost:${var.external_port}"
}