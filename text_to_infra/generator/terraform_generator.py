from __future__ import annotations

from pathlib import Path

from text_to_infra.parser.intent_extractor import InfraIntent


def write_terraform_stack(intent: InfraIntent, stack_dir: Path) -> None:
    stack_dir.mkdir(parents=True, exist_ok=True)

    versions = """terraform {
  required_version = ">= 1.5.0"

  required_providers {
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.23"
    }
  }
}
"""
    (stack_dir / "versions.tf").write_text(versions, encoding="utf-8")

    variables = f"""variable "namespace" {{
  type        = string
  description = "Kubernetes namespace for the workload."
  default     = "default"
}}

variable "release_name" {{
  type    = string
  default = "{intent.release_name}"
}}

variable "image" {{
  type    = string
  default = "{intent.image}"
}}

variable "replicas" {{
  type    = number
  default = {intent.replicas}
}}

variable "container_port" {{
  type    = number
  default = {intent.container_port}
}}
"""
    (stack_dir / "variables.tf").write_text(variables, encoding="utf-8")

    main = """provider "kubernetes" {
  # Configure via kubeconfig or env — see provider docs.
}

resource "kubernetes_deployment_v1" "app" {
  metadata {
    name      = var.release_name
    namespace = var.namespace
    labels = {
      "app.kubernetes.io/name" = var.release_name
    }
  }

  spec {
    replicas = var.replicas

    selector {
      match_labels = {
        app = var.release_name
      }
    }

    template {
      metadata {
        labels = {
          app = var.release_name
        }
      }

      spec {
        container {
          name  = var.release_name
          image = var.image

          port {
            name           = "http"
            container_port = var.container_port
          }
        }
      }
    }
  }
}

resource "kubernetes_service_v1" "app" {
  metadata {
    name      = var.release_name
    namespace = var.namespace
  }

  spec {
    type = "ClusterIP"

    selector = {
      app = var.release_name
    }

    port {
      name        = "http"
      port        = var.container_port
      target_port = "http"
    }
  }
}
"""
    (stack_dir / "main.tf").write_text(main, encoding="utf-8")

    outputs = """output "deployment_name" {
  value = kubernetes_deployment_v1.app.metadata[0].name
}

output "service_name" {
  value = kubernetes_service_v1.app.metadata[0].name
}
"""
    (stack_dir / "outputs.tf").write_text(outputs, encoding="utf-8")
