output "environnement" {
  description = "Environnement déployé"
  value       = local.env
}

output "reseau_frontend" {
  description = "Nom du réseau frontend"
  value       = docker_network.frontend.name
}

output "reseau_backend" {
  description = "Nom du réseau backend (isolé)"
  value       = docker_network.backend.name
}

output "url_application" {
  description = "URL d'accès à EduPredict AI via Nginx"
  value       = "http://localhost:${lookup(var.ports_proxy, local.env, 8000)}"
}

output "url_adminer" {
  description = "URL d'accès à Adminer"
  value       = module.data_services.url_adminer
}

output "conteneur_db" {
  description = "Nom du conteneur PostgreSQL"
  value       = module.data_services.nom_conteneur_db
}
