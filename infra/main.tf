locals {
  # Dans le workspace "default" on garde var.environnement ; sinon le workspace pilote l'environnement
  env     = terraform.workspace == "default" ? var.environnement : terraform.workspace
  prefixe = "${local.env}-edupredict"
}

# ---------- Réseaux isolés (même architecture que Docker Compose) ----------
resource "docker_network" "frontend" {
  name = "${local.prefixe}-frontend"
}

resource "docker_network" "backend" {
  name = "${local.prefixe}-backend"
}

# ---------- Module réutilisable : PostgreSQL + Redis + Adminer ----------
module "data_services" {
  source = "./modules/data_services"

  prefixe        = local.prefixe
  reseau_backend = docker_network.backend.name
  db_name        = var.db_name
  db_user        = var.db_user
  db_password    = var.db_password
  port_adminer   = lookup(var.ports_adminer, local.env, 8080)
  init_sql_path  = abspath("${path.module}/../db/init.sql")
}

# ---------- Image et conteneur applicatif (EduPredict AI) ----------
resource "docker_image" "app" {
  name         = "mehdiamchiche/edupredict-ai:${var.version_app}"
  keep_locally = true

  build {
    context = "${path.module}/.."
    build_args = {
      APP_VERSION = var.version_app
    }
  }
}

resource "docker_container" "app" {
  name    = "${local.prefixe}-app"
  image   = docker_image.app.image_id
  restart = "unless-stopped"

  env = [
    "DB_HOST=db",
    "DB_PORT=5432",
    "POSTGRES_DB=${var.db_name}",
    "POSTGRES_USER=${var.db_user}",
    "POSTGRES_PASSWORD=${var.db_password}",
    "REDIS_HOST=cache",
    "REDIS_PORT=6379",
  ]

  networks_advanced {
    name    = docker_network.frontend.name
    aliases = ["app"]
  }

  networks_advanced {
    name    = docker_network.backend.name
    aliases = ["app"]
  }

  depends_on = [module.data_services]
}

# ---------- Reverse proxy Nginx (seul point d'entrée de l'application) ----------
resource "docker_image" "nginx" {
  name         = "nginx:1.27-alpine"
  keep_locally = true
}

resource "docker_container" "proxy" {
  name    = "${local.prefixe}-proxy"
  image   = docker_image.nginx.image_id
  restart = "unless-stopped"

  ports {
    internal = 80
    external = lookup(var.ports_proxy, local.env, 8000)
  }

  volumes {
    host_path      = abspath("${path.module}/../proxy/default.conf")
    container_path = "/etc/nginx/conf.d/default.conf"
    read_only      = true
  }

  networks_advanced {
    name = docker_network.frontend.name
  }

  depends_on = [docker_container.app]
}
