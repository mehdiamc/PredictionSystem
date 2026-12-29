output "url_adminer" {
  description = "URL d'accès à l'interface Adminer"
  value       = "http://localhost:${var.port_adminer}"
}

output "nom_conteneur_db" {
  description = "Nom du conteneur PostgreSQL créé"
  value       = docker_container.db.name
}

output "nom_conteneur_cache" {
  description = "Nom du conteneur Redis créé"
  value       = docker_container.cache.name
}
