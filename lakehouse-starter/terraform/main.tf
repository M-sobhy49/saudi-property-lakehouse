locals {
  labels = {
    project    = "saudi-property-lakehouse"
    managed_by = "terraform"
  }

  expiration_ms = var.table_expiration_days == null ? null : var.table_expiration_days * 24 * 60 * 60 * 1000
  lab           = var.enable_lab_resources ? 1 : 0
}

# --- BigQuery (works in the free sandbox) -----------------------------------

resource "google_bigquery_dataset" "this" {
  for_each = toset(var.datasets)

  dataset_id                 = each.value
  location                   = var.location
  delete_contents_on_destroy = var.force_destroy
  labels                     = local.labels

  # The sandbox sets both of these to 60 days on its own; declaring them stops drift.
  default_table_expiration_ms     = local.expiration_ms
  default_partition_expiration_ms = local.expiration_ms
}

# --- Lab only: storage and service account (need a billed project) ---------
# terraform apply -var enable_lab_resources=true   (inside a Google Skills lab)

resource "google_storage_bucket" "landing" {
  count = local.lab

  name                        = "${var.name_prefix}-landing-${var.project_id}"
  location                    = var.location
  force_destroy               = var.force_destroy
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"
  labels                      = local.labels
}

resource "google_storage_bucket" "clean" {
  count = local.lab

  name                        = "${var.name_prefix}-clean-${var.project_id}"
  location                    = var.location
  force_destroy               = var.force_destroy
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"
  labels                      = local.labels

  # Practise in the lab: add a lifecycle rule that deletes cleaned files after 30 days
}

resource "google_service_account" "pipeline" {
  count = local.lab

  account_id   = "${var.name_prefix}-pipeline"
  display_name = "Saudi property lakehouse pipeline"
}

resource "google_storage_bucket_iam_member" "pipeline_landing" {
  count = local.lab

  bucket = google_storage_bucket.landing[0].name
  role   = "roles/storage.objectAdmin"
  member = "serviceAccount:${google_service_account.pipeline[0].email}"
}

resource "google_storage_bucket_iam_member" "pipeline_clean" {
  count = local.lab

  bucket = google_storage_bucket.clean[0].name
  role   = "roles/storage.objectAdmin"
  member = "serviceAccount:${google_service_account.pipeline[0].email}"
}

resource "google_bigquery_dataset_iam_member" "pipeline_editor" {
  for_each = var.enable_lab_resources ? toset(var.datasets) : toset([])

  dataset_id = google_bigquery_dataset.this[each.key].dataset_id
  role       = "roles/bigquery.dataEditor"
  member     = "serviceAccount:${google_service_account.pipeline[0].email}"
}

resource "google_project_iam_member" "pipeline_job_user" {
  count = local.lab

  project = var.project_id
  role    = "roles/bigquery.jobUser"
  member  = "serviceAccount:${google_service_account.pipeline[0].email}"
}
