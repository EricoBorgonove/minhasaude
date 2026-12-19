-- DDL de referência para revisão (não executar como migration).
CREATE SCHEMA IF NOT EXISTS health_spec;
SET search_path TO health_spec;
CREATE TABLE "user" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "email" varchar(254) NOT NULL,
  "password_hash" text NOT NULL,
  "birth_date" date NOT NULL,
  "is_active" boolean NOT NULL,
  "email_verified_at" timestamptz,
  "locale" text NOT NULL,
  "timezone" text NOT NULL,
  "role" text NOT NULL
);
CREATE TABLE "social_identity" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "provider" text NOT NULL,
  "subject" text NOT NULL,
  "user_id" uuid NOT NULL
);
CREATE TABLE "user_session" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "user_id" uuid NOT NULL,
  "session_key_hash" text NOT NULL,
  "device_label" text NOT NULL,
  "last_seen_at" timestamptz NOT NULL,
  "expires_at" timestamptz NOT NULL,
  "revoked_at" timestamptz
);
CREATE TABLE "privacy_acceptance" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "user_id" uuid NOT NULL,
  "document_version" text NOT NULL,
  "purpose" text NOT NULL,
  "accepted_at" timestamptz NOT NULL,
  "revoked_at" timestamptz
);
CREATE TABLE "health_profile" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "display_name" text NOT NULL,
  "blood_type" text,
  "notes" text
);
CREATE INDEX ON "health_profile" (owner_id);
CREATE TABLE "height_record" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "measured_at" timestamptz NOT NULL,
  "height_cm" numeric(18,6) NOT NULL
);
CREATE INDEX ON "height_record" (owner_id);
CREATE TABLE "health_condition" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "name" text NOT NULL,
  "onset_date" date,
  "status" text NOT NULL,
  "notes" text
);
CREATE INDEX ON "health_condition" (owner_id);
CREATE TABLE "allergy" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "name" text NOT NULL,
  "reaction" text,
  "severity" text
);
CREATE INDEX ON "allergy" (owner_id);
CREATE TABLE "clinical_history" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "kind" text NOT NULL,
  "description" text NOT NULL,
  "event_date" date
);
CREATE INDEX ON "clinical_history" (owner_id);
CREATE TABLE "emergency_contact" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "name" text NOT NULL,
  "relationship" text NOT NULL,
  "phone" text NOT NULL
);
CREATE INDEX ON "emergency_contact" (owner_id);
CREATE TABLE "dashboard_layout" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "breakpoint" text NOT NULL,
  "widgets" jsonb NOT NULL,
  "theme" text NOT NULL
);
CREATE INDEX ON "dashboard_layout" (owner_id);
CREATE TABLE "body_measurement" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "measured_at" timestamptz NOT NULL,
  "weight_kg" numeric(18,6),
  "fat_pct" numeric(18,6),
  "muscle_kg" numeric(18,6),
  "muscle_pct" numeric(18,6),
  "visceral_index" numeric(18,6),
  "visceral_scale" text,
  "bone_kg" numeric(18,6),
  "water_pct" numeric(18,6),
  "waist_cm" numeric(18,6),
  "bmi" numeric(18,6),
  "height_cm_snapshot" numeric(18,6),
  "bmr_kcal" numeric(18,6),
  "bmr_method" text,
  "notes" text,
  "source" text NOT NULL,
  "client_mutation_id" uuid
);
CREATE INDEX ON "body_measurement" (owner_id);
CREATE TABLE "body_dimension" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "measurement_id" uuid NOT NULL,
  "site" text NOT NULL,
  "value_cm" numeric(18,6) NOT NULL
);
CREATE INDEX ON "body_dimension" (owner_id);
CREATE TABLE "body_photo" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "measurement_id" uuid,
  "document_id" uuid NOT NULL,
  "captured_at" timestamptz NOT NULL,
  "view" text
);
CREATE INDEX ON "body_photo" (owner_id);
CREATE TABLE "glucose_reading" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "measured_at" timestamptz NOT NULL,
  "value_mg_dl" numeric(18,6) NOT NULL,
  "context" text NOT NULL,
  "minutes_after_meal" integer,
  "meal_id" uuid,
  "notes" text,
  "source" text NOT NULL,
  "client_mutation_id" uuid
);
CREATE INDEX ON "glucose_reading" (owner_id);
CREATE TABLE "blood_pressure_reading" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "measured_at" timestamptz NOT NULL,
  "systolic_mmhg" numeric(18,6) NOT NULL,
  "diastolic_mmhg" numeric(18,6) NOT NULL,
  "pulse_bpm" numeric(18,6),
  "arm" text,
  "posture" text,
  "rest_minutes" integer,
  "exercise_context" text,
  "notes" text,
  "source" text NOT NULL,
  "client_mutation_id" uuid
);
CREATE INDEX ON "blood_pressure_reading" (owner_id);
CREATE TABLE "vital_reading" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "measured_at" timestamptz NOT NULL,
  "kind" text NOT NULL,
  "value" numeric(18,6) NOT NULL,
  "unit" text NOT NULL,
  "context" text,
  "notes" text,
  "source" text NOT NULL,
  "client_mutation_id" uuid
);
CREATE INDEX ON "vital_reading" (owner_id);
CREATE TABLE "health_goal" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "metric_key" text NOT NULL,
  "baseline" numeric(18,6),
  "target" numeric(18,6) NOT NULL,
  "unit" text NOT NULL,
  "starts_on" date NOT NULL,
  "ends_on" date,
  "status" text NOT NULL,
  "notes" text
);
CREATE INDEX ON "health_goal" (owner_id);
CREATE TABLE "alert_threshold" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "metric_key" text NOT NULL,
  "context" text,
  "lower" numeric(18,6),
  "upper" numeric(18,6),
  "unit" text NOT NULL,
  "active" boolean NOT NULL,
  "effective_at" timestamptz NOT NULL,
  "source_label" text
);
CREATE INDEX ON "alert_threshold" (owner_id);
CREATE TABLE "document" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "object_key" text NOT NULL,
  "original_name" text NOT NULL,
  "mime_type" text NOT NULL,
  "size_bytes" bigint NOT NULL,
  "sha256" text NOT NULL,
  "category" text NOT NULL,
  "scan_status" text NOT NULL,
  "uploaded_at" timestamptz NOT NULL
);
CREATE INDEX ON "document" (owner_id);
CREATE TABLE "storage_quota" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "max_bytes" bigint NOT NULL,
  "used_bytes" bigint NOT NULL,
  "reserved_bytes" bigint NOT NULL
);
CREATE INDEX ON "storage_quota" (owner_id);
CREATE TABLE "beverage_type" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "name" text NOT NULL,
  "is_plain_water" boolean NOT NULL,
  "is_alcoholic" boolean NOT NULL
);
CREATE INDEX ON "beverage_type" (owner_id);
CREATE TABLE "hydration_log" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "consumed_at" timestamptz NOT NULL,
  "beverage_type_id" uuid NOT NULL,
  "volume_ml" numeric(18,6) NOT NULL,
  "meal_item_id" uuid,
  "notes" text,
  "source" text NOT NULL,
  "client_mutation_id" uuid
);
CREATE INDEX ON "hydration_log" (owner_id);
CREATE TABLE "quick_volume" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "volume_ml" numeric(18,6) NOT NULL,
  "position" integer NOT NULL
);
CREATE INDEX ON "quick_volume" (owner_id);
CREATE TABLE "food_source" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "name" text NOT NULL,
  "version" text NOT NULL,
  "license" text NOT NULL,
  "source_url" text NOT NULL,
  "imported_at" timestamptz NOT NULL
);
CREATE TABLE "nutrient" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "code" text NOT NULL,
  "name" text NOT NULL,
  "unit" text NOT NULL,
  "category" text NOT NULL
);
CREATE TABLE "food" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid,
  "source_id" uuid,
  "name" text NOT NULL,
  "external_id" text,
  "basis_unit" text NOT NULL,
  "basis_amount" numeric(18,6) NOT NULL,
  "density_g_ml" numeric(18,6),
  "revision" integer NOT NULL,
  "visibility" text NOT NULL
);
CREATE INDEX ON "food" (owner_id);
CREATE TABLE "food_nutrient" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid,
  "food_id" uuid NOT NULL,
  "nutrient_id" uuid NOT NULL,
  "amount" numeric(18,6),
  "estimated" boolean NOT NULL
);
CREATE INDEX ON "food_nutrient" (owner_id);
CREATE TABLE "food_portion" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid,
  "food_id" uuid NOT NULL,
  "label" text NOT NULL,
  "amount" numeric(18,6) NOT NULL,
  "unit" text NOT NULL
);
CREATE INDEX ON "food_portion" (owner_id);
CREATE TABLE "food_barcode" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid,
  "food_id" uuid NOT NULL,
  "barcode" text NOT NULL
);
CREATE INDEX ON "food_barcode" (owner_id);
CREATE TABLE "meal_type" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "name" text NOT NULL,
  "position" integer NOT NULL
);
CREATE INDEX ON "meal_type" (owner_id);
CREATE TABLE "meal" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "consumed_at" timestamptz NOT NULL,
  "meal_type_id" uuid NOT NULL,
  "notes" text,
  "source" text NOT NULL,
  "client_mutation_id" uuid
);
CREATE INDEX ON "meal" (owner_id);
CREATE TABLE "meal_item" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "meal_id" uuid NOT NULL,
  "food_id" uuid,
  "recipe_id" uuid,
  "label_snapshot" text NOT NULL,
  "quantity" numeric(18,6) NOT NULL,
  "unit" text NOT NULL,
  "nutrient_snapshot" jsonb NOT NULL,
  "source_snapshot" jsonb NOT NULL
);
CREATE INDEX ON "meal_item" (owner_id);
CREATE TABLE "favorite_meal" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "name" text NOT NULL,
  "items" jsonb NOT NULL
);
CREATE INDEX ON "favorite_meal" (owner_id);
CREATE TABLE "dietary_restriction" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "name" text NOT NULL,
  "kind" text NOT NULL,
  "notes" text
);
CREATE INDEX ON "dietary_restriction" (owner_id);
CREATE TABLE "recipe" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "name" text NOT NULL,
  "instructions" text,
  "yield_g" numeric(18,6),
  "portions" numeric(18,6) NOT NULL,
  "photo_id" uuid
);
CREATE INDEX ON "recipe" (owner_id);
CREATE TABLE "recipe_ingredient" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "recipe_id" uuid NOT NULL,
  "food_id" uuid NOT NULL,
  "quantity" numeric(18,6) NOT NULL,
  "unit" text NOT NULL
);
CREATE INDEX ON "recipe_ingredient" (owner_id);
CREATE TABLE "meal_plan" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "name" text NOT NULL,
  "week_start" date NOT NULL
);
CREATE INDEX ON "meal_plan" (owner_id);
CREATE TABLE "meal_plan_item" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "plan_id" uuid NOT NULL,
  "planned_date" date NOT NULL,
  "meal_type_id" uuid NOT NULL,
  "items" jsonb NOT NULL
);
CREATE INDEX ON "meal_plan_item" (owner_id);
CREATE TABLE "medication" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid,
  "name" text NOT NULL,
  "active_ingredient" text,
  "category" text NOT NULL,
  "strength" text,
  "form" text
);
CREATE INDEX ON "medication" (owner_id);
CREATE TABLE "treatment" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "medication_id" uuid NOT NULL,
  "status" text NOT NULL,
  "starts_on" date NOT NULL,
  "ends_on" date
);
CREATE INDEX ON "treatment" (owner_id);
CREATE TABLE "treatment_version" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "treatment_id" uuid NOT NULL,
  "effective_at" timestamptz NOT NULL,
  "dose_amount" numeric(18,6) NOT NULL,
  "dose_unit" text NOT NULL,
  "route" text,
  "instructions" text,
  "prescription_id" uuid,
  "prescriber" text
);
CREATE INDEX ON "treatment_version" (owner_id);
CREATE TABLE "medication_schedule" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "version_id" uuid NOT NULL,
  "kind" text NOT NULL,
  "rule" jsonb NOT NULL,
  "timezone" text NOT NULL
);
CREATE INDEX ON "medication_schedule" (owner_id);
CREATE TABLE "medication_intake" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "schedule_id" uuid,
  "version_id" uuid NOT NULL,
  "scheduled_at" timestamptz,
  "taken_at" timestamptz,
  "status" text NOT NULL,
  "quantity_used" numeric(18,6),
  "notes" text
);
CREATE INDEX ON "medication_intake" (owner_id);
CREATE TABLE "medication_stock" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "treatment_id" uuid NOT NULL,
  "unit" text NOT NULL,
  "quantity" numeric(18,6) NOT NULL,
  "minimum" numeric(18,6)
);
CREATE INDEX ON "medication_stock" (owner_id);
CREATE TABLE "stock_movement" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "stock_id" uuid NOT NULL,
  "intake_id" uuid,
  "kind" text NOT NULL,
  "delta" numeric(18,6) NOT NULL,
  "occurred_at" timestamptz NOT NULL,
  "notes" text
);
CREATE INDEX ON "stock_movement" (owner_id);
CREATE TABLE "exam_type" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid,
  "name" text NOT NULL,
  "category" text NOT NULL,
  "visibility" text NOT NULL
);
CREATE INDEX ON "exam_type" (owner_id);
CREATE TABLE "exam_parameter" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid,
  "exam_type_id" uuid NOT NULL,
  "name" text NOT NULL,
  "code" text,
  "default_unit" text
);
CREATE INDEX ON "exam_parameter" (owner_id);
CREATE TABLE "laboratory" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "name" text NOT NULL
);
CREATE INDEX ON "laboratory" (owner_id);
CREATE TABLE "laboratory_exam" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "exam_type_id" uuid NOT NULL,
  "laboratory_id" uuid,
  "collected_at" timestamptz NOT NULL,
  "reported_at" timestamptz,
  "document_id" uuid,
  "fasting_context" text
);
CREATE INDEX ON "laboratory_exam" (owner_id);
CREATE TABLE "exam_result" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "exam_id" uuid NOT NULL,
  "parameter_id" uuid NOT NULL,
  "original_value" text NOT NULL,
  "numeric_value" numeric(18,6),
  "qualifier" text,
  "unit" text,
  "method" text,
  "specimen" text,
  "reference_low" numeric(18,6),
  "reference_high" numeric(18,6),
  "reference_text" text,
  "normalized_value" numeric(18,6),
  "normalized_unit" text,
  "conversion_version" text
);
CREATE INDEX ON "exam_result" (owner_id);
CREATE TABLE "unit_conversion" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "metric_code" text NOT NULL,
  "from_unit" text NOT NULL,
  "to_unit" text NOT NULL,
  "factor" numeric(18,6) NOT NULL,
  "offset" numeric(18,6) NOT NULL,
  "version" text NOT NULL
);
CREATE TABLE "healthcare_professional" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "name" text NOT NULL,
  "specialty" text,
  "registration" text
);
CREATE INDEX ON "healthcare_professional" (owner_id);
CREATE TABLE "medical_appointment" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "professional_id" uuid,
  "specialty" text NOT NULL,
  "facility" text,
  "scheduled_at" timestamptz NOT NULL,
  "status" text NOT NULL,
  "kind" text NOT NULL,
  "reason" text,
  "notes" text,
  "guidance" text,
  "return_at" timestamptz
);
CREATE INDEX ON "medical_appointment" (owner_id);
CREATE TABLE "appointment_link" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "appointment_id" uuid NOT NULL,
  "exam_id" uuid,
  "treatment_id" uuid,
  "document_id" uuid,
  "referral" text
);
CREATE INDEX ON "appointment_link" (owner_id);
CREATE TABLE "vaccination_record" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "vaccine_name" text NOT NULL,
  "dose_label" text NOT NULL,
  "manufacturer" text,
  "lot" text,
  "administered_on" date NOT NULL,
  "facility" text,
  "next_due_on" date,
  "document_id" uuid,
  "notes" text,
  "source" text NOT NULL,
  "client_mutation_id" uuid
);
CREATE INDEX ON "vaccination_record" (owner_id);
CREATE TABLE "symptom_entry" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "name" text NOT NULL,
  "started_at" timestamptz NOT NULL,
  "ended_at" timestamptz,
  "intensity" integer NOT NULL,
  "location" text,
  "context" text,
  "factors" text,
  "associated" text,
  "notes" text,
  "source" text NOT NULL,
  "client_mutation_id" uuid
);
CREATE INDEX ON "symptom_entry" (owner_id);
CREATE TABLE "activity_type" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid,
  "name" text NOT NULL,
  "category" text NOT NULL,
  "visibility" text NOT NULL
);
CREATE INDEX ON "activity_type" (owner_id);
CREATE TABLE "activity_session" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "activity_type_id" uuid NOT NULL,
  "started_at" timestamptz NOT NULL,
  "duration_seconds" integer NOT NULL,
  "distance_m" numeric(18,6),
  "steps" integer,
  "energy_kcal" numeric(18,6),
  "energy_method" text,
  "mean_hr" numeric(18,6),
  "max_hr" numeric(18,6),
  "intensity" integer,
  "notes" text,
  "source" text NOT NULL,
  "client_mutation_id" uuid
);
CREATE INDEX ON "activity_session" (owner_id);
CREATE TABLE "exercise" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid,
  "name" text NOT NULL,
  "muscle_group" text,
  "visibility" text NOT NULL
);
CREATE INDEX ON "exercise" (owner_id);
CREATE TABLE "workout_plan" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "name" text NOT NULL,
  "notes" text
);
CREATE INDEX ON "workout_plan" (owner_id);
CREATE TABLE "workout_exercise" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "plan_id" uuid NOT NULL,
  "exercise_id" uuid NOT NULL,
  "position" integer NOT NULL,
  "sets" integer NOT NULL,
  "reps" integer,
  "load_kg" numeric(18,6),
  "rest_seconds" integer
);
CREATE INDEX ON "workout_exercise" (owner_id);
CREATE TABLE "workout_session" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "plan_id" uuid,
  "activity_session_id" uuid,
  "started_at" timestamptz NOT NULL,
  "ended_at" timestamptz
);
CREATE INDEX ON "workout_session" (owner_id);
CREATE TABLE "exercise_set" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "session_id" uuid NOT NULL,
  "exercise_id" uuid NOT NULL,
  "position" integer NOT NULL,
  "reps" integer NOT NULL,
  "load_kg" numeric(18,6),
  "rest_seconds" integer
);
CREATE INDEX ON "exercise_set" (owner_id);
CREATE TABLE "sleep_session" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "kind" text NOT NULL,
  "bed_at" timestamptz,
  "asleep_at" timestamptz NOT NULL,
  "awake_at" timestamptz NOT NULL,
  "quality" integer,
  "rested" integer,
  "notes" text,
  "source" text NOT NULL,
  "client_mutation_id" uuid
);
CREATE INDEX ON "sleep_session" (owner_id);
CREATE TABLE "sleep_interruption" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "sleep_id" uuid NOT NULL,
  "started_at" timestamptz NOT NULL,
  "ended_at" timestamptz NOT NULL
);
CREATE INDEX ON "sleep_interruption" (owner_id);
CREATE TABLE "wellness_entry" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "recorded_at" timestamptz NOT NULL,
  "mood" integer,
  "stress" integer,
  "anxiety" integer,
  "energy" integer,
  "journal" text,
  "source" text NOT NULL,
  "client_mutation_id" uuid
);
CREATE INDEX ON "wellness_entry" (owner_id);
CREATE TABLE "reminder" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "kind" text NOT NULL,
  "subject_ref" text,
  "title" text NOT NULL,
  "rule" jsonb NOT NULL,
  "timezone" text NOT NULL,
  "starts_at" timestamptz NOT NULL,
  "ends_at" timestamptz,
  "enabled" boolean NOT NULL,
  "channels" jsonb NOT NULL
);
CREATE INDEX ON "reminder" (owner_id);
CREATE TABLE "reminder_occurrence" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "reminder_id" uuid NOT NULL,
  "due_at" timestamptz NOT NULL,
  "state" text NOT NULL,
  "snoozed_until" timestamptz
);
CREATE INDEX ON "reminder_occurrence" (owner_id);
CREATE TABLE "notification_preference" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "channels" jsonb NOT NULL,
  "quiet_start" time,
  "quiet_end" time,
  "weekdays" jsonb NOT NULL,
  "timezone" text NOT NULL,
  "summary_frequency" text
);
CREATE INDEX ON "notification_preference" (owner_id);
CREATE TABLE "push_subscription" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "endpoint" text NOT NULL,
  "keys_encrypted" text NOT NULL,
  "revoked_at" timestamptz
);
CREATE INDEX ON "push_subscription" (owner_id);
CREATE TABLE "notification" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "occurrence_id" uuid,
  "event_key" text NOT NULL,
  "channel" text NOT NULL,
  "state" text NOT NULL,
  "scheduled_at" timestamptz NOT NULL,
  "sent_at" timestamptz,
  "read_at" timestamptz
);
CREATE INDEX ON "notification" (owner_id);
CREATE TABLE "alert_event" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "threshold_id" uuid NOT NULL,
  "record_ref" text NOT NULL,
  "occurred_at" timestamptz NOT NULL,
  "acknowledged_at" timestamptz
);
CREATE INDEX ON "alert_event" (owner_id);
CREATE TABLE "share_grant" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "kind" text NOT NULL,
  "token_hash" text NOT NULL,
  "scope" jsonb NOT NULL,
  "encrypted_snapshot" text NOT NULL,
  "expires_at" timestamptz NOT NULL,
  "revoked_at" timestamptz
);
CREATE INDEX ON "share_grant" (owner_id);
CREATE TABLE "emergency_card" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "selected_fields" jsonb NOT NULL,
  "updated_for_card_at" timestamptz NOT NULL
);
CREATE INDEX ON "emergency_card" (owner_id);
CREATE TABLE "import_job" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "module" text NOT NULL,
  "format" text NOT NULL,
  "document_id" uuid NOT NULL,
  "status" text NOT NULL,
  "mapping" jsonb NOT NULL,
  "checksum" text NOT NULL,
  "confirmed_at" timestamptz,
  "result_summary" jsonb
);
CREATE INDEX ON "import_job" (owner_id);
CREATE TABLE "import_row" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "job_id" uuid NOT NULL,
  "row_number" integer NOT NULL,
  "payload" jsonb NOT NULL,
  "status" text NOT NULL,
  "error_code" text,
  "record_id" uuid
);
CREATE INDEX ON "import_row" (owner_id);
CREATE TABLE "export_job" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "format" text NOT NULL,
  "scope" jsonb NOT NULL,
  "status" text NOT NULL,
  "document_id" uuid,
  "expires_at" timestamptz
);
CREATE INDEX ON "export_job" (owner_id);
CREATE TABLE "report_job" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "kind" text NOT NULL,
  "scope" jsonb NOT NULL,
  "format" text NOT NULL,
  "status" text NOT NULL,
  "document_id" uuid,
  "expires_at" timestamptz
);
CREATE INDEX ON "report_job" (owner_id);
CREATE TABLE "audit_event" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "actor_id" uuid,
  "action" text NOT NULL,
  "resource_type" text NOT NULL,
  "resource_id" uuid,
  "occurred_at" timestamptz NOT NULL,
  "request_id" uuid NOT NULL,
  "outcome" text NOT NULL
);
CREATE INDEX ON "audit_event" (owner_id);
CREATE TABLE "deletion_request" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "requested_at" timestamptz NOT NULL,
  "confirmed_at" timestamptz,
  "status" text NOT NULL,
  "due_at" timestamptz NOT NULL,
  "completed_at" timestamptz
);
CREATE INDEX ON "deletion_request" (owner_id);
CREATE TABLE "deletion_tombstone" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "subject_hash" text NOT NULL,
  "deleted_at" timestamptz NOT NULL,
  "expires_at" timestamptz NOT NULL
);
CREATE TABLE "mutation_receipt" (
  "id" uuid PRIMARY KEY,
  "created_at" timestamptz NOT NULL,
  "updated_at" timestamptz NOT NULL,
  "version" integer NOT NULL,
  "owner_id" uuid NOT NULL,
  "client_mutation_id" uuid NOT NULL,
  "resource_type" text NOT NULL,
  "request_hash" text NOT NULL,
  "response_status" integer NOT NULL,
  "resource_id" uuid,
  "expires_at" timestamptz NOT NULL
);
CREATE INDEX ON "mutation_receipt" (owner_id);
ALTER TABLE "social_identity" ADD FOREIGN KEY ("user_id") REFERENCES "user" (id);
ALTER TABLE "user_session" ADD FOREIGN KEY ("user_id") REFERENCES "user" (id);
ALTER TABLE "privacy_acceptance" ADD FOREIGN KEY ("user_id") REFERENCES "user" (id);
ALTER TABLE "health_profile" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "height_record" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "health_condition" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "allergy" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "clinical_history" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "emergency_contact" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "dashboard_layout" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "body_measurement" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "body_dimension" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "body_dimension" ADD FOREIGN KEY ("measurement_id") REFERENCES "body_measurement" (id);
ALTER TABLE "body_photo" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "body_photo" ADD FOREIGN KEY ("measurement_id") REFERENCES "body_measurement" (id);
ALTER TABLE "body_photo" ADD FOREIGN KEY ("document_id") REFERENCES "document" (id);
ALTER TABLE "glucose_reading" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "glucose_reading" ADD FOREIGN KEY ("meal_id") REFERENCES "meal" (id);
ALTER TABLE "blood_pressure_reading" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "vital_reading" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "health_goal" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "alert_threshold" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "document" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "storage_quota" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "beverage_type" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "hydration_log" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "hydration_log" ADD FOREIGN KEY ("beverage_type_id") REFERENCES "beverage_type" (id);
ALTER TABLE "hydration_log" ADD FOREIGN KEY ("meal_item_id") REFERENCES "meal_item" (id);
ALTER TABLE "quick_volume" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "food" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "food" ADD FOREIGN KEY ("source_id") REFERENCES "food_source" (id);
ALTER TABLE "food_nutrient" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "food_nutrient" ADD FOREIGN KEY ("food_id") REFERENCES "food" (id);
ALTER TABLE "food_nutrient" ADD FOREIGN KEY ("nutrient_id") REFERENCES "nutrient" (id);
ALTER TABLE "food_portion" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "food_portion" ADD FOREIGN KEY ("food_id") REFERENCES "food" (id);
ALTER TABLE "food_barcode" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "food_barcode" ADD FOREIGN KEY ("food_id") REFERENCES "food" (id);
ALTER TABLE "meal_type" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "meal" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "meal" ADD FOREIGN KEY ("meal_type_id") REFERENCES "meal_type" (id);
ALTER TABLE "meal_item" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "meal_item" ADD FOREIGN KEY ("meal_id") REFERENCES "meal" (id);
ALTER TABLE "meal_item" ADD FOREIGN KEY ("food_id") REFERENCES "food" (id);
ALTER TABLE "meal_item" ADD FOREIGN KEY ("recipe_id") REFERENCES "recipe" (id);
ALTER TABLE "favorite_meal" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "dietary_restriction" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "recipe" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "recipe" ADD FOREIGN KEY ("photo_id") REFERENCES "document" (id);
ALTER TABLE "recipe_ingredient" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "recipe_ingredient" ADD FOREIGN KEY ("recipe_id") REFERENCES "recipe" (id);
ALTER TABLE "recipe_ingredient" ADD FOREIGN KEY ("food_id") REFERENCES "food" (id);
ALTER TABLE "meal_plan" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "meal_plan_item" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "meal_plan_item" ADD FOREIGN KEY ("plan_id") REFERENCES "meal_plan" (id);
ALTER TABLE "meal_plan_item" ADD FOREIGN KEY ("meal_type_id") REFERENCES "meal_type" (id);
ALTER TABLE "medication" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "treatment" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "treatment" ADD FOREIGN KEY ("medication_id") REFERENCES "medication" (id);
ALTER TABLE "treatment_version" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "treatment_version" ADD FOREIGN KEY ("treatment_id") REFERENCES "treatment" (id);
ALTER TABLE "treatment_version" ADD FOREIGN KEY ("prescription_id") REFERENCES "document" (id);
ALTER TABLE "medication_schedule" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "medication_schedule" ADD FOREIGN KEY ("version_id") REFERENCES "treatment_version" (id);
ALTER TABLE "medication_intake" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "medication_intake" ADD FOREIGN KEY ("schedule_id") REFERENCES "medication_schedule" (id);
ALTER TABLE "medication_intake" ADD FOREIGN KEY ("version_id") REFERENCES "treatment_version" (id);
ALTER TABLE "medication_stock" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "medication_stock" ADD FOREIGN KEY ("treatment_id") REFERENCES "treatment" (id);
ALTER TABLE "stock_movement" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "stock_movement" ADD FOREIGN KEY ("stock_id") REFERENCES "medication_stock" (id);
ALTER TABLE "stock_movement" ADD FOREIGN KEY ("intake_id") REFERENCES "medication_intake" (id);
ALTER TABLE "exam_type" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "exam_parameter" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "exam_parameter" ADD FOREIGN KEY ("exam_type_id") REFERENCES "exam_type" (id);
ALTER TABLE "laboratory" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "laboratory_exam" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "laboratory_exam" ADD FOREIGN KEY ("exam_type_id") REFERENCES "exam_type" (id);
ALTER TABLE "laboratory_exam" ADD FOREIGN KEY ("laboratory_id") REFERENCES "laboratory" (id);
ALTER TABLE "laboratory_exam" ADD FOREIGN KEY ("document_id") REFERENCES "document" (id);
ALTER TABLE "exam_result" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "exam_result" ADD FOREIGN KEY ("exam_id") REFERENCES "laboratory_exam" (id);
ALTER TABLE "exam_result" ADD FOREIGN KEY ("parameter_id") REFERENCES "exam_parameter" (id);
ALTER TABLE "healthcare_professional" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "medical_appointment" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "medical_appointment" ADD FOREIGN KEY ("professional_id") REFERENCES "healthcare_professional" (id);
ALTER TABLE "appointment_link" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "appointment_link" ADD FOREIGN KEY ("appointment_id") REFERENCES "medical_appointment" (id);
ALTER TABLE "appointment_link" ADD FOREIGN KEY ("exam_id") REFERENCES "laboratory_exam" (id);
ALTER TABLE "appointment_link" ADD FOREIGN KEY ("treatment_id") REFERENCES "treatment" (id);
ALTER TABLE "appointment_link" ADD FOREIGN KEY ("document_id") REFERENCES "document" (id);
ALTER TABLE "vaccination_record" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "vaccination_record" ADD FOREIGN KEY ("document_id") REFERENCES "document" (id);
ALTER TABLE "symptom_entry" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "activity_type" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "activity_session" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "activity_session" ADD FOREIGN KEY ("activity_type_id") REFERENCES "activity_type" (id);
ALTER TABLE "exercise" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "workout_plan" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "workout_exercise" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "workout_exercise" ADD FOREIGN KEY ("plan_id") REFERENCES "workout_plan" (id);
ALTER TABLE "workout_exercise" ADD FOREIGN KEY ("exercise_id") REFERENCES "exercise" (id);
ALTER TABLE "workout_session" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "workout_session" ADD FOREIGN KEY ("plan_id") REFERENCES "workout_plan" (id);
ALTER TABLE "workout_session" ADD FOREIGN KEY ("activity_session_id") REFERENCES "activity_session" (id);
ALTER TABLE "exercise_set" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "exercise_set" ADD FOREIGN KEY ("session_id") REFERENCES "workout_session" (id);
ALTER TABLE "exercise_set" ADD FOREIGN KEY ("exercise_id") REFERENCES "exercise" (id);
ALTER TABLE "sleep_session" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "sleep_interruption" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "sleep_interruption" ADD FOREIGN KEY ("sleep_id") REFERENCES "sleep_session" (id);
ALTER TABLE "wellness_entry" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "reminder" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "reminder_occurrence" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "reminder_occurrence" ADD FOREIGN KEY ("reminder_id") REFERENCES "reminder" (id);
ALTER TABLE "notification_preference" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "push_subscription" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "notification" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "notification" ADD FOREIGN KEY ("occurrence_id") REFERENCES "reminder_occurrence" (id);
ALTER TABLE "alert_event" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "alert_event" ADD FOREIGN KEY ("threshold_id") REFERENCES "alert_threshold" (id);
ALTER TABLE "share_grant" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "emergency_card" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "import_job" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "import_job" ADD FOREIGN KEY ("document_id") REFERENCES "document" (id);
ALTER TABLE "import_row" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "import_row" ADD FOREIGN KEY ("job_id") REFERENCES "import_job" (id);
ALTER TABLE "export_job" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "export_job" ADD FOREIGN KEY ("document_id") REFERENCES "document" (id);
ALTER TABLE "report_job" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "report_job" ADD FOREIGN KEY ("document_id") REFERENCES "document" (id);
ALTER TABLE "audit_event" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "audit_event" ADD FOREIGN KEY ("actor_id") REFERENCES "user" (id);
ALTER TABLE "deletion_request" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);
ALTER TABLE "mutation_receipt" ADD FOREIGN KEY ("owner_id") REFERENCES "user" (id);

-- Constraints selecionadas; complementar no ORM conforme modelo lógico.
CREATE UNIQUE INDEX user_email_ci_unique ON "user" (lower(email));
ALTER TABLE social_identity ADD UNIQUE (provider,subject);
ALTER TABLE user_session ADD UNIQUE (session_key_hash);
ALTER TABLE health_profile ADD UNIQUE (owner_id);
ALTER TABLE storage_quota ADD UNIQUE (owner_id);
ALTER TABLE emergency_card ADD UNIQUE (owner_id);
ALTER TABLE notification_preference ADD UNIQUE (owner_id);
ALTER TABLE dashboard_layout ADD UNIQUE (owner_id,breakpoint);
ALTER TABLE nutrient ADD UNIQUE (code);
ALTER TABLE food_nutrient ADD UNIQUE (food_id,nutrient_id);
ALTER TABLE share_grant ADD UNIQUE (token_hash);
ALTER TABLE document ADD UNIQUE (object_key);
ALTER TABLE reminder_occurrence ADD UNIQUE (reminder_id,due_at);
ALTER TABLE notification ADD UNIQUE (owner_id,event_key,channel);
ALTER TABLE mutation_receipt ADD UNIQUE (owner_id,client_mutation_id);
ALTER TABLE import_row ADD UNIQUE (job_id,row_number);
ALTER TABLE medication_intake ADD UNIQUE (schedule_id,scheduled_at);
ALTER TABLE height_record ADD CHECK (height_cm > 0);
ALTER TABLE hydration_log ADD CHECK (volume_ml > 0);
ALTER TABLE sleep_session ADD CHECK (awake_at > asleep_at);
ALTER TABLE symptom_entry ADD CHECK (intensity BETWEEN 0 AND 10);
ALTER TABLE body_measurement ADD CHECK (fat_pct BETWEEN 0 AND 100 AND water_pct BETWEEN 0 AND 100);
ALTER TABLE medication_stock ADD CHECK (quantity >= 0);
