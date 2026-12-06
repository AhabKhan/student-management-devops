resource "docker_network" "app_network" {
  name = var.network_name
}

resource "docker_container" "student_app" {
  name  = var.container_name
  image = var.image_name

  ports {
    internal = 5000
    external = var.external_port
  }

  networks_advanced {
    name = docker_network.app_network.name
  }

  env = [
    "PORT=5000",
    "APP_VERSION=terraform-v1"
  ]
}