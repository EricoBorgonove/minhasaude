# Dicionário de dados

Campos obrigatórios não aceitam null, exceto opcionais marcados. Defaults são definidos no ORM; UUID/version/timestamps e owner são atribuídos pelo servidor. Campos de texto têm limites conforme contrato; padrão proposto 255 caracteres para nomes, 10 mil para notas.

## User — user (T02)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| email | varchar(254) | Não | E-mail normalizado em minúsculas; único (`unique` + `user_email_ci_unique` em `lower(email)`) |
| password | varchar(128) | Não | Hash Argon2id (coluna padrão do Django; ADR-012). Senha inutilizável em contas só OAuth |
| last_login | timestamptz | Sim | Último login (herdado de `AbstractBaseUser`) |
| birth_date | date | Não | Data de nascimento (maioridade 18+) |
| is_active | boolean | Não | Conta ativa |
| email_verified_at | timestamptz | Sim | Confirmação do e-mail; nulo = não verificada (sem acesso à saúde) |
| locale | varchar(16) | Não | Idioma, padrão `pt-BR` |
| timezone | varchar(64) | Não | Fuso IANA, padrão `America/Sao_Paulo` |
| role | varchar(16) | Não | `USER`, `SUPPORT`, `AUDITOR`, `ADMIN` ou `SUPER_ADMIN`; padrão `USER` (staff não lê saúde) |

## SocialIdentity — social_identity (T02)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| provider | varchar(16) | Não | `google` ou `apple` |
| subject | varchar(255) | Não | `sub` do id_token; único por provedor |
| user_id | uuid | Não | FK para User (RESTRICT); um vínculo por provedor por usuário |

## UserSession — user_session (T02)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| user_id | uuid | Não | FK para User |
| session_key_hash | varchar(64) | Não | SHA-256 da chave de sessão (a chave nunca é gravada); único |
| device_label | varchar(120) | Não | Resumo do navegador e sistema (ex.: "Chrome em macOS"); sem IP |
| last_seen_at | timestamptz | Não | Último uso (atualizado a cada 5 min) |
| expires_at | timestamptz | Não | Expiração (7 dias) |
| revoked_at | timestamptz | Sim | Encerramento (logout, revogação ou troca de senha) |

## PrivacyAcceptance — privacy_acceptance (T02)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| user_id | uuid | Não | FK para User |
| document_version | varchar(32) | Não | Versão do aviso aceita (`PRIVACY_POLICY_VERSION`) |
| purpose | varchar(32) | Não | `terms_privacy` ou `health_data` (consentimento específico, LGPD art. 11) |
| accepted_at | timestamptz | Não | Momento do aceite |
| revoked_at | timestamptz | Sim | Revogação do consentimento |

## HealthProfile — health_profile (T03)
Um por titular (`owner_id` único), criado sob demanda no primeiro `GET /profile`. Sem peso (D1); data de nascimento vem de `user.birth_date`; altura atual é derivada de `height_record`.
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista (`If-Match`/`ETag`, ADR-013) |
| owner_id | uuid | Não | FK para User (`RESTRICT`); sempre o titular da sessão, nunca exposto na API |
| display_name | varchar(255) | Não | Nome de exibição; vazio = não informado |
| blood_type | varchar(3) | Sim | `A+`, `A-`, `B+`, `B-`, `AB+`, `AB-`, `O+`, `O-` (check `health_profile_blood_type_valid`); nulo = não informado |
| notes | text (≤10 000) | Sim | Observações livres do titular |

## HeightRecord — height_record (T03)
Altura histórica (D1). Índice `height_owner_measured_idx` (owner, -measured_at).
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista (`If-Match`/`ETag`, ADR-013) |
| owner_id | uuid | Não | FK para User (`RESTRICT`); sempre o titular da sessão, nunca exposto na API |
| measured_at | timestamptz | Não | Data da medição; não futura e não anterior ao nascimento (fuso do titular) |
| height_cm | numeric(18,6) | Não | 50,0–272,0 cm (check `height_record_range`); API aceita 1 casa decimal |

## HealthCondition — health_condition (T03)
Índice `condition_owner_idx` (owner, -created_at).
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista (`If-Match`/`ETag`, ADR-013) |
| owner_id | uuid | Não | FK para User (`RESTRICT`); sempre o titular da sessão, nunca exposto na API |
| name | varchar(255) | Não | Nome informado pelo titular |
| onset_date | date | Sim | Início; não futuro e não anterior ao nascimento |
| status | varchar | Não | `active` (padrão), `controlled`, `resolved` (D3) |
| notes | text (≤10 000) | Sim | Observações |

## Allergy — allergy (T03)
Índice `allergy_owner_idx` (owner, -created_at). A tela exibe aviso de que o registro não garante segurança (D3).
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista (`If-Match`/`ETag`, ADR-013) |
| owner_id | uuid | Não | FK para User (`RESTRICT`); sempre o titular da sessão, nunca exposto na API |
| name | varchar(255) | Não | Substância/agente |
| reaction | text (≤10 000) | Sim | Reação descrita pelo titular |
| severity | varchar | Sim | `mild`, `moderate`, `severe`; nulo = não informado (D3) |

## ClinicalHistory — clinical_history (T03)
Índice `clinical_owner_idx` (owner, -created_at).
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista (`If-Match`/`ETag`, ADR-013) |
| owner_id | uuid | Não | FK para User (`RESTRICT`); sempre o titular da sessão, nunca exposto na API |
| kind | varchar(24) | Não | `surgery`, `family_history`, `hospitalization`, `other` (D2) |
| description | text (≤10 000) | Não | Descrição |
| event_date | date | Sim | Não futura; anterior ao nascimento só para `family_history` |

## EmergencyContact — emergency_contact (T03)
Máximo de 10 por titular (D8, `409 emergency_contact_limit`). Índice `contact_owner_idx` (owner, -created_at).
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista (`If-Match`/`ETag`, ADR-013) |
| owner_id | uuid | Não | FK para User (`RESTRICT`); sempre o titular da sessão, nunca exposto na API |
| name | varchar(255) | Não | Nome do contato (que consentiu, conforme aviso na tela) |
| relationship | varchar(100) | Não | Relação com o titular |
| phone | varchar(32) | Não | 8–15 dígitos; aceita `+`, espaço, parênteses, ponto e hífen |

## IdempotencyRecord — idempotency_record (T03, core)
Repetições de `POST` com `Idempotency-Key` (D5, ADR-013). Sem `version`: registro imutável. Expira em 24 h; purga diária por Celery beat (`core.purge_idempotency_records`). Único (`owner_id`, `key`) — `idempotency_owner_key_unique`; índice `idempotency_created_idx` (created_at).
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | bigint | Não | Identificador sequencial interno (nunca exposto) |
| owner_id | uuid | Não | FK para User (`CASCADE`) |
| key | uuid | Não | Valor do cabeçalho `Idempotency-Key` |
| fingerprint | varchar(64) | Não | SHA-256 de método, caminho e corpo |
| response_status | smallint | Não | Status 2xx original |
| response_body | jsonb | Não | Corpo original (pode conter texto do próprio titular; nunca logado) |
| created_at | timestamptz | Não | Criação UTC |

## DashboardLayout — dashboard_layout (T04)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| breakpoint | text | Não | breakpoint |
| widgets | jsonb | Não | widgets |
| theme | text | Não | theme |

## BodyMeasurement — body_measurement (T05)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| measured_at | timestamptz | Não | measured at |
| weight_kg | numeric(18,6) | Sim | weight kg |
| fat_pct | numeric(18,6) | Sim | fat pct |
| muscle_kg | numeric(18,6) | Sim | muscle kg |
| muscle_pct | numeric(18,6) | Sim | muscle pct |
| visceral_index | numeric(18,6) | Sim | visceral index |
| visceral_scale | text | Sim | visceral scale |
| bone_kg | numeric(18,6) | Sim | bone kg |
| water_pct | numeric(18,6) | Sim | water pct |
| waist_cm | numeric(18,6) | Sim | waist cm |
| bmi | numeric(18,6) | Sim | bmi |
| height_cm_snapshot | numeric(18,6) | Sim | height cm snapshot |
| bmr_kcal | numeric(18,6) | Sim | bmr kcal |
| bmr_method | text | Sim | bmr method |
| notes | text | Sim | notes |
| source | text | Não | source |
| client_mutation_id | uuid | Sim | client mutation id |

## BodyDimension — body_dimension (T05)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| measurement_id | uuid | Não | FK para BodyMeasurement |
| site | text | Não | site |
| value_cm | numeric(18,6) | Não | value cm |

## BodyPhoto — body_photo (T05)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| measurement_id | uuid | Sim | FK para BodyMeasurement |
| document_id | uuid | Não | FK para Document |
| captured_at | timestamptz | Não | captured at |
| view | text | Sim | view |

## GlucoseReading — glucose_reading (T06)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| measured_at | timestamptz | Não | measured at |
| value_mg_dl | numeric(18,6) | Não | value mg dl |
| context | text | Não | context |
| minutes_after_meal | integer | Sim | minutes after meal |
| meal_id | uuid | Sim | FK para Meal |
| notes | text | Sim | notes |
| source | text | Não | source |
| client_mutation_id | uuid | Sim | client mutation id |

## BloodPressureReading — blood_pressure_reading (T07)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| measured_at | timestamptz | Não | measured at |
| systolic_mmhg | numeric(18,6) | Não | systolic mmhg |
| diastolic_mmhg | numeric(18,6) | Não | diastolic mmhg |
| pulse_bpm | numeric(18,6) | Sim | pulse bpm |
| arm | text | Sim | arm |
| posture | text | Sim | posture |
| rest_minutes | integer | Sim | rest minutes |
| exercise_context | text | Sim | exercise context |
| notes | text | Sim | notes |
| source | text | Não | source |
| client_mutation_id | uuid | Sim | client mutation id |

## VitalReading — vital_reading (T07)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| measured_at | timestamptz | Não | measured at |
| kind | text | Não | kind |
| value | numeric(18,6) | Não | value |
| unit | text | Não | unit |
| context | text | Sim | context |
| notes | text | Sim | notes |
| source | text | Não | source |
| client_mutation_id | uuid | Sim | client mutation id |

## HealthGoal — health_goal (T08)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| metric_key | text | Não | metric key |
| baseline | numeric(18,6) | Sim | baseline |
| target | numeric(18,6) | Não | target |
| unit | text | Não | unit |
| starts_on | date | Não | starts on |
| ends_on | date | Sim | ends on |
| status | text | Não | status |
| notes | text | Sim | notes |

## AlertThreshold — alert_threshold (T08)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| metric_key | text | Não | metric key |
| context | text | Sim | context |
| lower | numeric(18,6) | Sim | lower |
| upper | numeric(18,6) | Sim | upper |
| unit | text | Não | unit |
| active | boolean | Não | active |
| effective_at | timestamptz | Não | effective at |
| source_label | text | Sim | source label |

## Document — document (T09)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| object_key | text | Não | object key |
| original_name | text | Não | original name |
| mime_type | text | Não | mime type |
| size_bytes | bigint | Não | size bytes |
| sha256 | text | Não | sha256 |
| category | text | Não | category |
| scan_status | text | Não | scan status |
| uploaded_at | timestamptz | Não | uploaded at |

## StorageQuota — storage_quota (T09)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| max_bytes | bigint | Não | max bytes |
| used_bytes | bigint | Não | used bytes |
| reserved_bytes | bigint | Não | reserved bytes |

## BeverageType — beverage_type (T10)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| name | text | Não | name |
| is_plain_water | boolean | Não | is plain water |
| is_alcoholic | boolean | Não | is alcoholic |

## HydrationLog — hydration_log (T10)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| consumed_at | timestamptz | Não | consumed at |
| beverage_type_id | uuid | Não | FK para BeverageType |
| volume_ml | numeric(18,6) | Não | volume ml |
| meal_item_id | uuid | Sim | FK para MealItem |
| notes | text | Sim | notes |
| source | text | Não | source |
| client_mutation_id | uuid | Sim | client mutation id |

## QuickVolume — quick_volume (T10)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| volume_ml | numeric(18,6) | Não | volume ml |
| position | integer | Não | position |

## FoodSource — food_source (T11)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| name | text | Não | name |
| version | text | Não | Controle otimista |
| license | text | Não | license |
| source_url | text | Não | source url |
| imported_at | timestamptz | Não | imported at |

## Nutrient — nutrient (T11)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| code | text | Não | code |
| name | text | Não | name |
| unit | text | Não | unit |
| category | text | Não | category |

## Food — food (T11)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Sim | FK para User |
| source_id | uuid | Sim | FK para FoodSource |
| name | text | Não | name |
| external_id | text | Sim | external id |
| basis_unit | text | Não | basis unit |
| basis_amount | numeric(18,6) | Não | basis amount |
| density_g_ml | numeric(18,6) | Sim | density g ml |
| revision | integer | Não | revision |
| visibility | text | Não | visibility |

## FoodNutrient — food_nutrient (T11)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Sim | FK para User |
| food_id | uuid | Não | FK para Food |
| nutrient_id | uuid | Não | FK para Nutrient |
| amount | numeric(18,6) | Sim | amount |
| estimated | boolean | Não | estimated |

## FoodPortion — food_portion (T11)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Sim | FK para User |
| food_id | uuid | Não | FK para Food |
| label | text | Não | label |
| amount | numeric(18,6) | Não | amount |
| unit | text | Não | unit |

## FoodBarcode — food_barcode (T11)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Sim | FK para User |
| food_id | uuid | Não | FK para Food |
| barcode | text | Não | barcode |

## MealType — meal_type (T12)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| name | text | Não | name |
| position | integer | Não | position |

## Meal — meal (T12)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| consumed_at | timestamptz | Não | consumed at |
| meal_type_id | uuid | Não | FK para MealType |
| notes | text | Sim | notes |
| source | text | Não | source |
| client_mutation_id | uuid | Sim | client mutation id |

## MealItem — meal_item (T12)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| meal_id | uuid | Não | FK para Meal |
| food_id | uuid | Sim | FK para Food |
| recipe_id | uuid | Sim | FK para Recipe |
| label_snapshot | text | Não | label snapshot |
| quantity | numeric(18,6) | Não | quantity |
| unit | text | Não | unit |
| nutrient_snapshot | jsonb | Não | nutrient snapshot |
| source_snapshot | jsonb | Não | source snapshot |

## FavoriteMeal — favorite_meal (T12)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| name | text | Não | name |
| items | jsonb | Não | items |

## DietaryRestriction — dietary_restriction (T12)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| name | text | Não | name |
| kind | text | Não | kind |
| notes | text | Sim | notes |

## Recipe — recipe (T13)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| name | text | Não | name |
| instructions | text | Sim | instructions |
| yield_g | numeric(18,6) | Sim | yield g |
| portions | numeric(18,6) | Não | portions |
| photo_id | uuid | Sim | FK para Document |

## RecipeIngredient — recipe_ingredient (T13)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| recipe_id | uuid | Não | FK para Recipe |
| food_id | uuid | Não | FK para Food |
| quantity | numeric(18,6) | Não | quantity |
| unit | text | Não | unit |

## MealPlan — meal_plan (T13)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| name | text | Não | name |
| week_start | date | Não | week start |

## MealPlanItem — meal_plan_item (T13)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| plan_id | uuid | Não | FK para MealPlan |
| planned_date | date | Não | planned date |
| meal_type_id | uuid | Não | FK para MealType |
| items | jsonb | Não | items |

## Medication — medication (T14)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Sim | FK para User |
| name | text | Não | name |
| active_ingredient | text | Sim | active ingredient |
| category | text | Não | category |
| strength | text | Sim | strength |
| form | text | Sim | form |

## Treatment — treatment (T14)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| medication_id | uuid | Não | FK para Medication |
| status | text | Não | status |
| starts_on | date | Não | starts on |
| ends_on | date | Sim | ends on |

## TreatmentVersion — treatment_version (T14)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| treatment_id | uuid | Não | FK para Treatment |
| effective_at | timestamptz | Não | effective at |
| dose_amount | numeric(18,6) | Não | dose amount |
| dose_unit | text | Não | dose unit |
| route | text | Sim | route |
| instructions | text | Sim | instructions |
| prescription_id | uuid | Sim | FK para Document |
| prescriber | text | Sim | prescriber |

## MedicationSchedule — medication_schedule (T14)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| version_id | uuid | Não | FK para TreatmentVersion |
| kind | text | Não | kind |
| rule | jsonb | Não | rule |
| timezone | text | Não | timezone |

## MedicationIntake — medication_intake (T14)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| schedule_id | uuid | Sim | FK para MedicationSchedule |
| version_id | uuid | Não | FK para TreatmentVersion |
| scheduled_at | timestamptz | Sim | scheduled at |
| taken_at | timestamptz | Sim | taken at |
| status | text | Não | status |
| quantity_used | numeric(18,6) | Sim | quantity used |
| notes | text | Sim | notes |

## MedicationStock — medication_stock (T14)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| treatment_id | uuid | Não | FK para Treatment |
| unit | text | Não | unit |
| quantity | numeric(18,6) | Não | quantity |
| minimum | numeric(18,6) | Sim | minimum |

## StockMovement — stock_movement (T14)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| stock_id | uuid | Não | FK para MedicationStock |
| intake_id | uuid | Sim | FK para MedicationIntake |
| kind | text | Não | kind |
| delta | numeric(18,6) | Não | delta |
| occurred_at | timestamptz | Não | occurred at |
| notes | text | Sim | notes |

## ExamType — exam_type (T15)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Sim | FK para User |
| name | text | Não | name |
| category | text | Não | category |
| visibility | text | Não | visibility |

## ExamParameter — exam_parameter (T15)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Sim | FK para User |
| exam_type_id | uuid | Não | FK para ExamType |
| name | text | Não | name |
| code | text | Sim | code |
| default_unit | text | Sim | default unit |

## Laboratory — laboratory (T15)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| name | text | Não | name |

## LaboratoryExam — laboratory_exam (T15)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| exam_type_id | uuid | Não | FK para ExamType |
| laboratory_id | uuid | Sim | FK para Laboratory |
| collected_at | timestamptz | Não | collected at |
| reported_at | timestamptz | Sim | reported at |
| document_id | uuid | Sim | FK para Document |
| fasting_context | text | Sim | fasting context |

## ExamResult — exam_result (T15)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| exam_id | uuid | Não | FK para LaboratoryExam |
| parameter_id | uuid | Não | FK para ExamParameter |
| original_value | text | Não | original value |
| numeric_value | numeric(18,6) | Sim | numeric value |
| qualifier | text | Sim | qualifier |
| unit | text | Sim | unit |
| method | text | Sim | method |
| specimen | text | Sim | specimen |
| reference_low | numeric(18,6) | Sim | reference low |
| reference_high | numeric(18,6) | Sim | reference high |
| reference_text | text | Sim | reference text |
| normalized_value | numeric(18,6) | Sim | normalized value |
| normalized_unit | text | Sim | normalized unit |
| conversion_version | text | Sim | conversion version |

## UnitConversion — unit_conversion (T15)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| metric_code | text | Não | metric code |
| from_unit | text | Não | from unit |
| to_unit | text | Não | to unit |
| factor | numeric(18,6) | Não | factor |
| offset | numeric(18,6) | Não | offset |
| version | text | Não | Controle otimista |

## HealthcareProfessional — healthcare_professional (T16)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| name | text | Não | name |
| specialty | text | Sim | specialty |
| registration | text | Sim | registration |

## MedicalAppointment — medical_appointment (T16)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| professional_id | uuid | Sim | FK para HealthcareProfessional |
| specialty | text | Não | specialty |
| facility | text | Sim | facility |
| scheduled_at | timestamptz | Não | scheduled at |
| status | text | Não | status |
| kind | text | Não | kind |
| reason | text | Sim | reason |
| notes | text | Sim | notes |
| guidance | text | Sim | guidance |
| return_at | timestamptz | Sim | return at |

## AppointmentLink — appointment_link (T16)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| appointment_id | uuid | Não | FK para MedicalAppointment |
| exam_id | uuid | Sim | FK para LaboratoryExam |
| treatment_id | uuid | Sim | FK para Treatment |
| document_id | uuid | Sim | FK para Document |
| referral | text | Sim | referral |

## VaccinationRecord — vaccination_record (T17)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| vaccine_name | text | Não | vaccine name |
| dose_label | text | Não | dose label |
| manufacturer | text | Sim | manufacturer |
| lot | text | Sim | lot |
| administered_on | date | Não | administered on |
| facility | text | Sim | facility |
| next_due_on | date | Sim | next due on |
| document_id | uuid | Sim | FK para Document |
| notes | text | Sim | notes |
| source | text | Não | source |
| client_mutation_id | uuid | Sim | client mutation id |

## SymptomEntry — symptom_entry (T18)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| name | text | Não | name |
| started_at | timestamptz | Não | started at |
| ended_at | timestamptz | Sim | ended at |
| intensity | integer | Não | intensity |
| location | text | Sim | location |
| context | text | Sim | context |
| factors | text | Sim | factors |
| associated | text | Sim | associated |
| notes | text | Sim | notes |
| source | text | Não | source |
| client_mutation_id | uuid | Sim | client mutation id |

## ActivityType — activity_type (T19)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Sim | FK para User |
| name | text | Não | name |
| category | text | Não | category |
| visibility | text | Não | visibility |

## ActivitySession — activity_session (T19)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| activity_type_id | uuid | Não | FK para ActivityType |
| started_at | timestamptz | Não | started at |
| duration_seconds | integer | Não | duration seconds |
| distance_m | numeric(18,6) | Sim | distance m |
| steps | integer | Sim | steps |
| energy_kcal | numeric(18,6) | Sim | energy kcal |
| energy_method | text | Sim | energy method |
| mean_hr | numeric(18,6) | Sim | mean hr |
| max_hr | numeric(18,6) | Sim | max hr |
| intensity | integer | Sim | intensity |
| notes | text | Sim | notes |
| source | text | Não | source |
| client_mutation_id | uuid | Sim | client mutation id |

## Exercise — exercise (T19)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Sim | FK para User |
| name | text | Não | name |
| muscle_group | text | Sim | muscle group |
| visibility | text | Não | visibility |

## WorkoutPlan — workout_plan (T19)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| name | text | Não | name |
| notes | text | Sim | notes |

## WorkoutExercise — workout_exercise (T19)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| plan_id | uuid | Não | FK para WorkoutPlan |
| exercise_id | uuid | Não | FK para Exercise |
| position | integer | Não | position |
| sets | integer | Não | sets |
| reps | integer | Sim | reps |
| load_kg | numeric(18,6) | Sim | load kg |
| rest_seconds | integer | Sim | rest seconds |

## WorkoutSession — workout_session (T19)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| plan_id | uuid | Sim | FK para WorkoutPlan |
| activity_session_id | uuid | Sim | FK para ActivitySession |
| started_at | timestamptz | Não | started at |
| ended_at | timestamptz | Sim | ended at |

## ExerciseSet — exercise_set (T19)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| session_id | uuid | Não | FK para WorkoutSession |
| exercise_id | uuid | Não | FK para Exercise |
| position | integer | Não | position |
| reps | integer | Não | reps |
| load_kg | numeric(18,6) | Sim | load kg |
| rest_seconds | integer | Sim | rest seconds |

## SleepSession — sleep_session (T20)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| kind | text | Não | kind |
| bed_at | timestamptz | Sim | bed at |
| asleep_at | timestamptz | Não | asleep at |
| awake_at | timestamptz | Não | awake at |
| quality | integer | Sim | quality |
| rested | integer | Sim | rested |
| notes | text | Sim | notes |
| source | text | Não | source |
| client_mutation_id | uuid | Sim | client mutation id |

## SleepInterruption — sleep_interruption (T20)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| sleep_id | uuid | Não | FK para SleepSession |
| started_at | timestamptz | Não | started at |
| ended_at | timestamptz | Não | ended at |

## WellnessEntry — wellness_entry (T20)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| recorded_at | timestamptz | Não | recorded at |
| mood | integer | Sim | mood |
| stress | integer | Sim | stress |
| anxiety | integer | Sim | anxiety |
| energy | integer | Sim | energy |
| journal | text | Sim | journal |
| source | text | Não | source |
| client_mutation_id | uuid | Sim | client mutation id |

## Reminder — reminder (T22)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| kind | text | Não | kind |
| subject_ref | text | Sim | subject ref |
| title | text | Não | title |
| rule | jsonb | Não | rule |
| timezone | text | Não | timezone |
| starts_at | timestamptz | Não | starts at |
| ends_at | timestamptz | Sim | ends at |
| enabled | boolean | Não | enabled |
| channels | jsonb | Não | channels |

## ReminderOccurrence — reminder_occurrence (T22)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| reminder_id | uuid | Não | FK para Reminder |
| due_at | timestamptz | Não | due at |
| state | text | Não | state |
| snoozed_until | timestamptz | Sim | snoozed until |

## NotificationPreference — notification_preference (T22)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| channels | jsonb | Não | channels |
| quiet_start | time | Sim | quiet start |
| quiet_end | time | Sim | quiet end |
| weekdays | jsonb | Não | weekdays |
| timezone | text | Não | timezone |
| summary_frequency | text | Sim | summary frequency |

## PushSubscription — push_subscription (T22)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| endpoint | text | Não | endpoint |
| keys_encrypted | text | Não | keys encrypted |
| revoked_at | timestamptz | Sim | revoked at |

## Notification — notification (T22)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| occurrence_id | uuid | Sim | FK para ReminderOccurrence |
| event_key | text | Não | event key |
| channel | text | Não | channel |
| state | text | Não | state |
| scheduled_at | timestamptz | Não | scheduled at |
| sent_at | timestamptz | Sim | sent at |
| read_at | timestamptz | Sim | read at |

## AlertEvent — alert_event (T22)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| threshold_id | uuid | Não | FK para AlertThreshold |
| record_ref | text | Não | record ref |
| occurred_at | timestamptz | Não | occurred at |
| acknowledged_at | timestamptz | Sim | acknowledged at |

## ShareGrant — share_grant (T23)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| kind | text | Não | kind |
| token_hash | text | Não | token hash |
| scope | jsonb | Não | scope |
| encrypted_snapshot | text | Não | encrypted snapshot |
| expires_at | timestamptz | Não | expires at |
| revoked_at | timestamptz | Sim | revoked at |

## EmergencyCard — emergency_card (T23)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| selected_fields | jsonb | Não | selected fields |
| updated_for_card_at | timestamptz | Não | updated for card at |

## ImportJob — import_job (T24)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| module | text | Não | module |
| format | text | Não | format |
| document_id | uuid | Não | FK para Document |
| status | text | Não | status |
| mapping | jsonb | Não | mapping |
| checksum | text | Não | checksum |
| confirmed_at | timestamptz | Sim | confirmed at |
| result_summary | jsonb | Sim | result summary |

## ImportRow — import_row (T24)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| job_id | uuid | Não | FK para ImportJob |
| row_number | integer | Não | row number |
| payload | jsonb | Não | payload |
| status | text | Não | status |
| error_code | text | Sim | error code |
| record_id | uuid | Sim | record id |

## ExportJob — export_job (T24)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| format | text | Não | format |
| scope | jsonb | Não | scope |
| status | text | Não | status |
| document_id | uuid | Sim | FK para Document |
| expires_at | timestamptz | Sim | expires at |

## ReportJob — report_job (T26)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| kind | text | Não | kind |
| scope | jsonb | Não | scope |
| format | text | Não | format |
| status | text | Não | status |
| document_id | uuid | Sim | FK para Document |
| expires_at | timestamptz | Sim | expires at |

## AuditEvent — audit_event (T27)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| actor_id | uuid | Sim | FK para User |
| action | text | Não | action |
| resource_type | text | Não | resource type |
| resource_id | uuid | Sim | resource id |
| occurred_at | timestamptz | Não | occurred at |
| request_id | uuid | Não | request id |
| outcome | text | Não | outcome |

## DeletionRequest — deletion_request (T27)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| requested_at | timestamptz | Não | requested at |
| confirmed_at | timestamptz | Sim | confirmed at |
| status | text | Não | status |
| due_at | timestamptz | Não | due at |
| completed_at | timestamptz | Sim | completed at |

## DeletionTombstone — deletion_tombstone (T27)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| subject_hash | text | Não | subject hash |
| deleted_at | timestamptz | Não | deleted at |
| expires_at | timestamptz | Não | expires at |

## MutationReceipt — mutation_receipt (T28)
| Campo | Tipo lógico | Nulo | Descrição |
|---|---|---|---|
| id | uuid | Não | Identificador UUID |
| created_at | timestamptz | Não | Criação UTC |
| updated_at | timestamptz | Não | Última alteração UTC |
| version | integer | Não | Controle otimista |
| owner_id | uuid | Não | FK para User |
| client_mutation_id | uuid | Não | client mutation id |
| resource_type | text | Não | resource type |
| request_hash | text | Não | request hash |
| response_status | integer | Não | response status |
| resource_id | uuid | Sim | resource id |
| expires_at | timestamptz | Não | expires at |
