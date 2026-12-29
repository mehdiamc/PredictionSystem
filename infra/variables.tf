variable "environnement" {
  description = "Nom de l'environnement cible (dev, recette ou prod)"
  type        = string
  default     = "dev"

  validation {
    condition     = contains(["dev", "recette", "prod"], var.environnement)
    error_message = "L'environnement doit être dev, recette ou prod."
  }
}

variable "ports_proxy" {
  description = "Port hôte publié pour le reverse proxy Nginx selon l'environnement"
  type        = map(number)
  default = {
    dev     = 8000
    recette = 8001
    prod    = 8002
  }
}

variable "ports_adminer" {
  description = "Port hôte publié pour Adminer selon l'environnement"
  type        = map(number)
  default = {
    dev     = 8080
    recette = 8081
    prod    = 8082
  }
}

variable "version_app" {
  description = "Tag de l'image Docker EduPredict AI"
  type        = string
  default     = "1.0.0"
}

variable "db_name" {
  description = "Nom de la base PostgreSQL"
  type        = string
  default     = "edupredict"
}

variable "db_user" {
  description = "Utilisateur PostgreSQL"
  type        = string
  default     = "edupredict"
}

variable "db_password" {
  description = "Mot de passe PostgreSQL (fourni via TF_VAR_db_password, jamais versionné)"
  type        = string
  sensitive   = true
}
