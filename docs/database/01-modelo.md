# Modelo lógico PostgreSQL

Modelo proposto, não migrations. Django ORM é fonte de verdade; DDL de referência não deve ser aplicado diretamente. UUID PK, timestamptz UTC, numeric(18,6), version bigint lógica, owner_id indexado. FKs com ON DELETE RESTRICT como padrão, serviços de expurgo explícitos; catálogos compartilhados somente leitura por usuário.

## Fundação do repositório — foundation
Sem novas tabelas: projeções ou infraestrutura.
## Contas, autenticação e sessões — accounts
- **User** (user): 
- **SocialIdentity** (social_identity): user_id → User
- **UserSession** (user_session): user_id → User
- **PrivacyAcceptance** (privacy_acceptance): user_id → User
## Perfil e histórico de saúde — profiles
- **HealthProfile** (health_profile): owner_id → User
- **HeightRecord** (height_record): owner_id → User
- **HealthCondition** (health_condition): owner_id → User
- **Allergy** (allergy): owner_id → User
- **ClinicalHistory** (clinical_history): owner_id → User
- **EmergencyContact** (emergency_contact): owner_id → User
## Design system, navegação e dashboard — dashboard
- **DashboardLayout** (dashboard_layout): owner_id → User
## Peso e composição corporal — body_metrics
- **BodyMeasurement** (body_measurement): owner_id → User
- **BodyDimension** (body_dimension): owner_id → User, measurement_id → BodyMeasurement
- **BodyPhoto** (body_photo): owner_id → User, measurement_id → BodyMeasurement, document_id → Document
## Glicemia — glucose
- **GlucoseReading** (glucose_reading): owner_id → User, meal_id → Meal
## Pressão arterial e sinais vitais — vitals
- **BloodPressureReading** (blood_pressure_reading): owner_id → User
- **VitalReading** (vital_reading): owner_id → User
## Metas e limites individuais — goals
- **HealthGoal** (health_goal): owner_id → User
- **AlertThreshold** (alert_threshold): owner_id → User
## Documentos privados — documents
- **Document** (document): owner_id → User
- **StorageQuota** (storage_quota): owner_id → User
## Hidratação — hydration
- **BeverageType** (beverage_type): owner_id → User
- **HydrationLog** (hydration_log): owner_id → User, beverage_type_id → BeverageType, meal_item_id → MealItem
- **QuickVolume** (quick_volume): owner_id → User
## Catálogo nutricional — nutrition_catalog
- **FoodSource** (food_source): 
- **Nutrient** (nutrient): 
- **Food** (food): owner_id → User, source_id → FoodSource
- **FoodNutrient** (food_nutrient): owner_id → User, food_id → Food, nutrient_id → Nutrient
- **FoodPortion** (food_portion): owner_id → User, food_id → Food
- **FoodBarcode** (food_barcode): owner_id → User, food_id → Food
## Diário alimentar — nutrition
- **MealType** (meal_type): owner_id → User
- **Meal** (meal): owner_id → User, meal_type_id → MealType
- **MealItem** (meal_item): owner_id → User, meal_id → Meal, food_id → Food, recipe_id → Recipe
- **FavoriteMeal** (favorite_meal): owner_id → User
- **DietaryRestriction** (dietary_restriction): owner_id → User
## Receitas e planejamento alimentar — recipes
- **Recipe** (recipe): owner_id → User, photo_id → Document
- **RecipeIngredient** (recipe_ingredient): owner_id → User, recipe_id → Recipe, food_id → Food
- **MealPlan** (meal_plan): owner_id → User
- **MealPlanItem** (meal_plan_item): owner_id → User, plan_id → MealPlan, meal_type_id → MealType
## Medicamentos e suplementos — medications
- **Medication** (medication): owner_id → User
- **Treatment** (treatment): owner_id → User, medication_id → Medication
- **TreatmentVersion** (treatment_version): owner_id → User, treatment_id → Treatment, prescription_id → Document
- **MedicationSchedule** (medication_schedule): owner_id → User, version_id → TreatmentVersion
- **MedicationIntake** (medication_intake): owner_id → User, schedule_id → MedicationSchedule, version_id → TreatmentVersion
- **MedicationStock** (medication_stock): owner_id → User, treatment_id → Treatment
- **StockMovement** (stock_movement): owner_id → User, stock_id → MedicationStock, intake_id → MedicationIntake
## Exames laboratoriais — laboratory
- **ExamType** (exam_type): owner_id → User
- **ExamParameter** (exam_parameter): owner_id → User, exam_type_id → ExamType
- **Laboratory** (laboratory): owner_id → User
- **LaboratoryExam** (laboratory_exam): owner_id → User, exam_type_id → ExamType, laboratory_id → Laboratory, document_id → Document
- **ExamResult** (exam_result): owner_id → User, exam_id → LaboratoryExam, parameter_id → ExamParameter
- **UnitConversion** (unit_conversion): 
## Consultas e histórico clínico — appointments
- **HealthcareProfessional** (healthcare_professional): owner_id → User
- **MedicalAppointment** (medical_appointment): owner_id → User, professional_id → HealthcareProfessional
- **AppointmentLink** (appointment_link): owner_id → User, appointment_id → MedicalAppointment, exam_id → LaboratoryExam, treatment_id → Treatment, document_id → Document
## Vacinação — vaccination
- **VaccinationRecord** (vaccination_record): owner_id → User, document_id → Document
## Diário de sintomas — symptoms
- **SymptomEntry** (symptom_entry): owner_id → User
## Atividades físicas e treinos — activities
- **ActivityType** (activity_type): owner_id → User
- **ActivitySession** (activity_session): owner_id → User, activity_type_id → ActivityType
- **Exercise** (exercise): owner_id → User
- **WorkoutPlan** (workout_plan): owner_id → User
- **WorkoutExercise** (workout_exercise): owner_id → User, plan_id → WorkoutPlan, exercise_id → Exercise
- **WorkoutSession** (workout_session): owner_id → User, plan_id → WorkoutPlan, activity_session_id → ActivitySession
- **ExerciseSet** (exercise_set): owner_id → User, session_id → WorkoutSession, exercise_id → Exercise
## Sono e bem-estar emocional — wellness
- **SleepSession** (sleep_session): owner_id → User
- **SleepInterruption** (sleep_interruption): owner_id → User, sleep_id → SleepSession
- **WellnessEntry** (wellness_entry): owner_id → User
## Calendário e linha do tempo — timeline
Sem novas tabelas: projeções ou infraestrutura.
## Lembretes e notificações — reminders
- **Reminder** (reminder): owner_id → User
- **ReminderOccurrence** (reminder_occurrence): owner_id → User, reminder_id → Reminder
- **NotificationPreference** (notification_preference): owner_id → User
- **PushSubscription** (push_subscription): owner_id → User
- **Notification** (notification): owner_id → User, occurrence_id → ReminderOccurrence
- **AlertEvent** (alert_event): owner_id → User, threshold_id → AlertThreshold
## Ficha de emergência e compartilhamento — sharing
- **ShareGrant** (share_grant): owner_id → User
- **EmergencyCard** (emergency_card): owner_id → User
## Importação e exportação — data_io
- **ImportJob** (import_job): owner_id → User, document_id → Document
- **ImportRow** (import_row): owner_id → User, job_id → ImportJob
- **ExportJob** (export_job): owner_id → User, document_id → Document
## Estatísticas, correlações e tendências — analytics
Sem novas tabelas: projeções ou infraestrutura.
## Relatórios PDF, Excel e resumos — reports
- **ReportJob** (report_job): owner_id → User, document_id → Document
## Painel administrativo SaaS e privacidade — administration
- **AuditEvent** (audit_event): owner_id → User, actor_id → User
- **DeletionRequest** (deletion_request): owner_id → User
- **DeletionTombstone** (deletion_tombstone): 
## PWA e sincronização — offline
- **MutationReceipt** (mutation_receipt): owner_id → User
## Observabilidade, backup e deploy — operations
Sem novas tabelas: projeções ou infraestrutura.
## Homologação V1.0 — release
Sem novas tabelas: projeções ou infraestrutura.
## Integridade
- HealthProfile, StorageQuota, EmergencyCard, NotificationPreference: unique owner_id; DashboardLayout unique(owner_id,breakpoint).
- User email case-insensitive único (normalizar + unique lower); SocialIdentity unique(provider,subject); UserSession hash unique.
- FoodNutrient unique(food_id,nutrient_id); FoodBarcode index barcode, admitir candidatos conflitantes; Nutrient code unique; catálogo global publicado só staff autorizado.
- MedicationIntake unique(schedule_id,scheduled_at) para programados; StockMovement intake_id único para consumo (correções como evento separado); lock de estoque; não permitir saldo negativo.
- ReminderOccurrence unique(reminder_id,due_at); Notification unique(owner_id,event_key,channel); MutationReceipt unique(owner_id,client_mutation_id); hash de requisição diferente causa 409.
- ImportRow unique(job_id,row_number); ShareGrant token_hash unique; Document object_key unique; StorageQuota used+reserved <= max salvo redução administrativa sinalizada.
- FK de titularidade validada pelo serviço e testes; para relações entre registros privados usar constraints compostas owner/id quando viável; nenhum owner editável. Índices (owner_id, measured_at/consumed_at/started_at, id), e filtros de estado por domínio.
- Referências opcionais a módulos posteriores (GlucoseReading.meal_id, HydrationLog.meal_item_id, MealItem.recipe_id) adicionadas nas tarefas T12/T13, não antes do alvo existir.
- Source enum MANUAL, IMPORTED_CSV, IMPORTED_XLSX, IMPORTED_JSON. Registros importados preservam original em ImportRow temporário e origem/metadados relevantes no registro. Não criar origens futuras até implementação.
