variable "project_id" {
  description = "GCP project ID (your BigQuery sandbox project, or a Google Skills lab project)"
  type        = string
}

variable "region" {
  description = "Default region for regional resources"
  type        = string
  default     = "us-central1"
}

variable "location" {
  description = "Location for BigQuery datasets (and buckets in lab mode): US, EU, or a region such as me-central2"
  type        = string
  default     = "US"
}

variable "name_prefix" {
  description = "Prefix for resource names; bucket names must be globally unique"
  type        = string
  default     = "saudi-re"
}

variable "force_destroy" {
  description = "Allow terraform destroy to delete non-empty buckets and datasets (fine for learning, never for production)"
  type        = bool
  default     = true
}

variable "datasets" {
  description = "BigQuery datasets to create"
  type        = list(string)
  default     = ["raw", "staging", "intermediate", "marts"]
}

variable "table_expiration_days" {
  description = <<-EOT
    Default table and partition expiry for every dataset, in days. The BigQuery
    sandbox caps both at 60 days and sets them itself, so leaving them out of the
    code causes drift on the next plan. Set to null in a billed project for no expiry.
  EOT
  type        = number
  default     = 60
  nullable    = true

  validation {
    condition     = var.table_expiration_days == null ? true : (var.table_expiration_days >= 1 && var.table_expiration_days <= 60)
    error_message = "Use 1 to 60 days (the sandbox limit), or null in a billed project."
  }
}

variable "enable_lab_resources" {
  description = <<-EOT
    Also create the GCS buckets and the pipeline service account. These need a
    billed project, so leave this false in the sandbox and set it to true only
    inside a Google Skills lab project.
  EOT
  type        = bool
  default     = false
}
