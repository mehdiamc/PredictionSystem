# Volumes persistants : les données survivent au remplacement des conteneurs
resource "docker_volume" "pgdata" {
  name = "${var.prefixe}-pgdata"
}

resource "docker_volume" "redisdata" {
  name = "${var.prefixe}-redisdata"
}

# Images (keep_locally = true évite de tout retélécharger après un destroy)
resource "docker_image" "postgres" {
  name         = "postgres:16-alpine"
  keep_locally = true
}

resource "docker_image" "redis" {
  name         = "redis:7-alpine"
  keep_locally = true
}

resource "docker_image" "adminer" {
  name         = "adminer:4"
  keep_locally = true
}

resource "docker_container" "db" {
  name    = "${var.prefixe}-db"
  image   = docker_image.postgres.image_id
  restart = "unless-stopped"

  env = [
    "POSTGRES_DB=${var.db_name}",
    "POSTGRES_USER=${var.db_user}",
    "POSTGRES_PASSWORD=${var.db_password}",
  ]

  volumes {
    volume_name    = docker_volume.pgdata.name
    container_path = "/var/lib/postgresql/data"
  }

  volumes {
    host_path      = var.init_sql_path
    container_path = "/docker-entrypoint-initdb.d/01_init.sql"
    read_only      = true
  }

  networks_advanced {
    name    = var.reseau_backend
    aliases = ["db"]
  }
}

resource "docker_container" "cache" {
  name    = "${var.prefixe}-cache"
  image   = docker_image.redis.image_id
  restart = "unless-stopped"
  command = ["redis-server", "--appendonly", "yes"]

  volumes {
    volume_name    = docker_volume.redisdata.name
    container_path = "/data"
  }

  networks_advanced {
    name    = var.reseau_backend
    aliases = ["cache"]
  }
}

resource "docker_container" "adminer" {
  name    = "${var.prefixe}-adminer"
  image   = docker_image.adminer.image_id
  restart = "unless-stopped"

  ports {
    internal = 8080
    external = var.port_adminer
  }

  networks_advanced {
    name = var.reseau_backend
  }

  depends_on = [docker_container.db]
}
