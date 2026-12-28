output "datasets" {
  value = [for d in google_bigquery_dataset.this : d.dataset_id]
}

output "landing_bucket" {
  description = "Empty unless enable_lab_resources = true"
  value       = one(google_storage_bucket.landing[*].name)
}

output "clean_bucket" {
  description = "Empty unless enable_lab_resources = true"
  value       = one(google_storage_bucket.clean[*].name)
}

output "pipeline_service_account" {
  description = "Empty unless enable_lab_resources = true"
  value       = one(google_service_account.pipeline[*].email)
}
