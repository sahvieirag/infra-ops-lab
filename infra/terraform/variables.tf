variable "project_id" {
  description = "GCP Project ID"
  type        = string
}

variable "region" {
  description = "GCP Region"
  type        = string
  default     = "southamerica-east1"
}

variable "vpc_network" {
  description = "VPC Network name"
  type        = string
  default     = "megashop-prod-vpc"
}

variable "carrier_api_key" {
  description = "API key do integrador de frete"
  type        = string
  default     = "EXAMPLE_INSECURE_HARDCODED_KEY_99887766"
}
