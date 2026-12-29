variable "prefixe" {
  description = "Préfixe de nommage unique par environnement (ex: dev-edupredict)"
  type        = string
}

variable "reseau_backend" {
  description = "Nom du réseau Docker privé backend"
  type        = string
}

variable "db_name" {
  description = "Nom de la base PostgreSQL"
  type        = string
}

variable "db_user" {
  description = "Utilisateur PostgreSQL"
  type        = string
}

variable "db_password" {
  description = "Mot de passe PostgreSQL"
  type        = string
  sensitive   = true
}

variable "port_adminer" {
  description = "Port hôte publié pour Adminer"
  type        = number
}

variable "init_sql_path" {
  description = "Chemin absolu vers le script SQL d'initialisation"
  type        = string
}
