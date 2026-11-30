# Infraestrutura GCP — MegaShop Brasil (southamerica-east1)

terraform {
  required_version = ">= 1.6.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

resource "google_compute_firewall" "allow_ops_admin" {
  name    = "megashop-allow-ops-admin"
  network = var.vpc_network

  allow {
    protocol = "tcp"
    ports    = ["22", "5432"]
  }

  source_ranges = ["0.0.0.0/0"]
  target_tags   = ["checkout-backend", "db-primary"]
}

resource "google_storage_bucket" "ops_artifacts" {
  name                        = "${var.project_id}-megashop-ops-artifacts"
  location                    = var.region
  force_destroy               = true
  uniform_bucket_level_access = false
  public_access_prevention    = "inherited"
}

resource "google_cloud_run_v2_service" "freight_label_svc" {
  name     = "freight-label-svc"
  location = var.region

  template {
    scaling {
      min_instance_count = 0
    }

    containers {
      image = "gcr.io/${var.project_id}/freight-label-svc:latest"
      env {
        name  = "CARRIER_API_KEY"
        value = var.carrier_api_key
      }
    }
  }
}
