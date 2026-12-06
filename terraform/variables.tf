variable "network_name" {
  description = "Docker network name for the Student Management System"
  type        = string
  default     = "student_mgmt_tf_net"
}

variable "container_name" {
  description = "Name of the provisioned Docker container"
  type        = string
  default     = "student-mgmt-terraform"
}

variable "image_name" {
  description = "Docker image name and tag to run"
  type        = string
  default     = "student-mgmt-app:v1"
}

variable "external_port" {
  description = "Host port mapped to container port 5000"
  type        = number
  default     = 5002
}