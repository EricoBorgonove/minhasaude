# Contratos REST internos

Prefixo /api/v1/. OpenAPI 3.0.3 em openapi.json (rascunho contratual a ser reconciliado com serializers e CI). Nunca publique Swagger/ReDoc na Internet nesta versão. Autenticação por sessão Django cookie HttpOnly/Secure/SameSite=Lax, CSRF em métodos mutáveis (incluindo login); Nginx mesmo origin.

## Convenções
JSON UTF-8, UUID, decimal como string, datas ISO 8601 UTC. Filtros from/to (limite inicial inclusivo e final exclusivo) em séries/listas de eventos, cursor opaco + limit <=100, 400 validação, 401 ausência de login, 403 permissão de papel, 404 objeto alheio/inexistente, 409 conflito/version/idempotência, 413 excesso, 429 rate limit. Erro: {code,message,field_errors,request_id}. If-Match: versão em PATCH/DELETE; 409 se obsoleta. Idempotency-Key UUID em POST com efeito persistente. Campos de owner/source/derived nunca podem ser forjados. A relação nested deriva da URL, não de payload.


## T02
- `POST /auth/register` → 200; Público controlado.
- `POST /auth/verify-email` → 200; Público controlado.
- `POST /auth/login` → 200; Público controlado.
- `POST /auth/logout` → 204; Sessão e permissão obrigatórias.
- `POST /auth/password/forgot` → 200; Público controlado.
- `POST /auth/password/reset` → 200; Público controlado.
- `GET /auth/oauth/{provider}/start` → 200; Público controlado.
- `GET /auth/oauth/{provider}/callback` → 200; Público controlado.
- `GET /auth/me` → 200; Sessão e permissão obrigatórias.
- `GET /auth/sessions` → 200; Sessão e permissão obrigatórias.
- `POST /auth/sessions/{id}/revoke` → 200; Sessão e permissão obrigatórias.

## T03
- `GET /profile` → 200; HealthProfile (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /profile` → 200; HealthProfile (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /heights` → 200; HeightRecord (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /heights` → 201; HeightRecord (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /heights/{id}` → 200; HeightRecord (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /heights/{id}` → 200; HeightRecord (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /heights/{id}` → 204; HeightRecord (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /conditions` → 200; HealthCondition (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /conditions` → 201; HealthCondition (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /conditions/{id}` → 200; HealthCondition (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /conditions/{id}` → 200; HealthCondition (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /conditions/{id}` → 204; HealthCondition (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /allergies` → 200; Allergy (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /allergies` → 201; Allergy (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /allergies/{id}` → 200; Allergy (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /allergies/{id}` → 200; Allergy (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /allergies/{id}` → 204; Allergy (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /clinical-history` → 200; ClinicalHistory (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /clinical-history` → 201; ClinicalHistory (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /clinical-history/{id}` → 200; ClinicalHistory (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /clinical-history/{id}` → 200; ClinicalHistory (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /clinical-history/{id}` → 204; ClinicalHistory (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /emergency-contacts` → 200; EmergencyContact (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /emergency-contacts` → 201; EmergencyContact (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /emergency-contacts/{id}` → 200; EmergencyContact (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /emergency-contacts/{id}` → 200; EmergencyContact (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /emergency-contacts/{id}` → 204; EmergencyContact (projeção autorizada). Sessão e permissão obrigatórias.

## T04
- `GET /dashboard/layout` → 200; DashboardLayout (projeção autorizada). Sessão e permissão obrigatórias.
- `PUT /dashboard/layout` → 200; DashboardLayout (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /dashboard/summary` → 200; Sessão e permissão obrigatórias.

## T05
- `GET /body/measurements` → 200; BodyMeasurement (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /body/measurements` → 201; BodyMeasurement (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /body/measurements/{id}` → 200; BodyMeasurement (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /body/measurements/{id}` → 200; BodyMeasurement (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /body/measurements/{id}` → 204; BodyMeasurement (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /body/measurements/{id}/dimensions` → 200; BodyDimension (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /body/measurements/{id}/dimensions` → 201; BodyDimension (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /body/photos` → 200; BodyPhoto (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /body/photos` → 201; BodyPhoto (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /body/photos/{id}` → 200; BodyPhoto (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /body/photos/{id}` → 200; BodyPhoto (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /body/photos/{id}` → 204; BodyPhoto (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /body/series` → 200; Sessão e permissão obrigatórias.

## T06
- `GET /glucose/readings` → 200; GlucoseReading (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /glucose/readings` → 201; GlucoseReading (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /glucose/readings/{id}` → 200; GlucoseReading (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /glucose/readings/{id}` → 200; GlucoseReading (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /glucose/readings/{id}` → 204; GlucoseReading (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /glucose/series` → 200; Sessão e permissão obrigatórias.

## T07
- `GET /vitals/blood-pressure` → 200; BloodPressureReading (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /vitals/blood-pressure` → 201; BloodPressureReading (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /vitals/blood-pressure/{id}` → 200; BloodPressureReading (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /vitals/blood-pressure/{id}` → 200; BloodPressureReading (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /vitals/blood-pressure/{id}` → 204; BloodPressureReading (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /vitals/readings` → 200; VitalReading (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /vitals/readings` → 201; VitalReading (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /vitals/readings/{id}` → 200; VitalReading (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /vitals/readings/{id}` → 200; VitalReading (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /vitals/readings/{id}` → 204; VitalReading (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /vitals/series` → 200; Sessão e permissão obrigatórias.

## T08
- `GET /goals` → 200; HealthGoal (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /goals` → 201; HealthGoal (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /goals/{id}` → 200; HealthGoal (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /goals/{id}` → 200; HealthGoal (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /goals/{id}` → 204; HealthGoal (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /thresholds` → 200; AlertThreshold (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /thresholds` → 201; AlertThreshold (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /thresholds/{id}` → 200; AlertThreshold (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /thresholds/{id}` → 200; AlertThreshold (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /thresholds/{id}` → 204; AlertThreshold (projeção autorizada). Sessão e permissão obrigatórias.

## T09
- `GET /documents` → 200; Document (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /documents` → 200; Document (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /documents/{id}` → 200; Document (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /documents/{id}` → 204; Document (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /documents/{id}/download` → 200; Sessão e permissão obrigatórias.

## T10
- `GET /hydration/types` → 200; BeverageType (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /hydration/types` → 201; BeverageType (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /hydration/types/{id}` → 200; BeverageType (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /hydration/types/{id}` → 200; BeverageType (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /hydration/types/{id}` → 204; BeverageType (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /hydration/logs` → 200; HydrationLog (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /hydration/logs` → 201; HydrationLog (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /hydration/logs/{id}` → 200; HydrationLog (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /hydration/logs/{id}` → 200; HydrationLog (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /hydration/logs/{id}` → 204; HydrationLog (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /hydration/quick-volumes` → 200; QuickVolume (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /hydration/quick-volumes` → 201; QuickVolume (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /hydration/quick-volumes/{id}` → 200; QuickVolume (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /hydration/quick-volumes/{id}` → 200; QuickVolume (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /hydration/quick-volumes/{id}` → 204; QuickVolume (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /hydration/summary` → 200; Sessão e permissão obrigatórias.

## T11
- `GET /foods` → 200; Food (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /foods` → 201; Food (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /foods/{id}` → 200; Food (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /foods/{id}` → 200; Food (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /foods/{id}` → 204; Food (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /foods/{id}/nutrients` → 200; FoodNutrient (projeção autorizada). Sessão e permissão obrigatórias.
- `PUT /foods/{id}/nutrients` → 200; FoodNutrient (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /foods/{id}/portions` → 200; FoodPortion (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /foods/{id}/portions` → 201; FoodPortion (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /foods/barcode/{barcode}` → 200; Sessão e permissão obrigatórias.
- `GET /nutrients` → 200; Nutrient (projeção autorizada). Sessão e permissão obrigatórias.

## T12
- `GET /nutrition/meal-types` → 200; MealType (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /nutrition/meal-types` → 201; MealType (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /nutrition/meal-types/{id}` → 200; MealType (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /nutrition/meal-types/{id}` → 200; MealType (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /nutrition/meal-types/{id}` → 204; MealType (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /nutrition/meals` → 200; Meal (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /nutrition/meals` → 201; Meal (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /nutrition/meals/{id}` → 200; Meal (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /nutrition/meals/{id}` → 200; Meal (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /nutrition/meals/{id}` → 204; Meal (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /nutrition/meals/{id}/items` → 200; MealItem (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /nutrition/meals/{id}/items` → 201; MealItem (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /nutrition/items/{id}` → 200; MealItem (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /nutrition/items/{id}` → 204; MealItem (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /nutrition/favorites` → 200; FavoriteMeal (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /nutrition/favorites` → 201; FavoriteMeal (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /nutrition/favorites/{id}` → 200; FavoriteMeal (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /nutrition/favorites/{id}` → 200; FavoriteMeal (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /nutrition/favorites/{id}` → 204; FavoriteMeal (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /nutrition/restrictions` → 200; DietaryRestriction (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /nutrition/restrictions` → 201; DietaryRestriction (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /nutrition/restrictions/{id}` → 200; DietaryRestriction (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /nutrition/restrictions/{id}` → 200; DietaryRestriction (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /nutrition/restrictions/{id}` → 204; DietaryRestriction (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /nutrition/summary` → 200; Sessão e permissão obrigatórias.

## T13
- `GET /recipes` → 200; Recipe (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /recipes` → 201; Recipe (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /recipes/{id}` → 200; Recipe (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /recipes/{id}` → 200; Recipe (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /recipes/{id}` → 204; Recipe (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /recipes/{id}/ingredients` → 200; RecipeIngredient (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /recipes/{id}/ingredients` → 201; RecipeIngredient (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /recipes/{id}/calculate` → 200; Sessão e permissão obrigatórias.
- `GET /meal-plans` → 200; MealPlan (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /meal-plans` → 201; MealPlan (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /meal-plans/{id}` → 200; MealPlan (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /meal-plans/{id}` → 200; MealPlan (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /meal-plans/{id}` → 204; MealPlan (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /meal-plans/{id}/items` → 200; MealPlanItem (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /meal-plans/{id}/items` → 201; MealPlanItem (projeção autorizada). Sessão e permissão obrigatórias.

## T14
- `GET /medications/catalog` → 200; Medication (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /medications/catalog` → 201; Medication (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /medications/catalog/{id}` → 200; Medication (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /medications/catalog/{id}` → 200; Medication (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /medications/catalog/{id}` → 204; Medication (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /medications/treatments` → 200; Treatment (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /medications/treatments` → 201; Treatment (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /medications/treatments/{id}` → 200; Treatment (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /medications/treatments/{id}` → 200; Treatment (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /medications/treatments/{id}` → 204; Treatment (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /medications/treatments/{id}/versions` → 200; TreatmentVersion (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /medications/treatments/{id}/versions` → 201; TreatmentVersion (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /medications/versions/{id}/schedules` → 200; MedicationSchedule (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /medications/versions/{id}/schedules` → 201; MedicationSchedule (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /medications/intakes` → 200; MedicationIntake (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /medications/intakes` → 201; MedicationIntake (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /medications/intakes/{id}/correct` → 200; Sessão e permissão obrigatórias.
- `GET /medications/stock` → 200; MedicationStock (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /medications/stock/{id}/movements` → 200; StockMovement (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /medications/stock/{id}/movements` → 201; StockMovement (projeção autorizada). Sessão e permissão obrigatórias.

## T15
- `GET /labs/types` → 200; ExamType (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /labs/types` → 201; ExamType (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /labs/types/{id}/parameters` → 200; ExamParameter (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /labs/types/{id}/parameters` → 201; ExamParameter (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /labs/laboratories` → 200; Laboratory (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /labs/laboratories` → 201; Laboratory (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /labs/laboratories/{id}` → 200; Laboratory (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /labs/laboratories/{id}` → 200; Laboratory (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /labs/laboratories/{id}` → 204; Laboratory (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /labs/exams` → 200; LaboratoryExam (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /labs/exams` → 201; LaboratoryExam (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /labs/exams/{id}` → 200; LaboratoryExam (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /labs/exams/{id}` → 200; LaboratoryExam (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /labs/exams/{id}` → 204; LaboratoryExam (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /labs/exams/{id}/results` → 200; ExamResult (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /labs/exams/{id}/results` → 201; ExamResult (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /labs/results/{id}` → 200; ExamResult (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /labs/results/{id}` → 204; ExamResult (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /labs/series` → 200; Sessão e permissão obrigatórias.

## T16
- `GET /appointments/professionals` → 200; HealthcareProfessional (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /appointments/professionals` → 201; HealthcareProfessional (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /appointments/professionals/{id}` → 200; HealthcareProfessional (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /appointments/professionals/{id}` → 200; HealthcareProfessional (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /appointments/professionals/{id}` → 204; HealthcareProfessional (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /appointments` → 200; MedicalAppointment (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /appointments` → 201; MedicalAppointment (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /appointments/{id}` → 200; MedicalAppointment (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /appointments/{id}` → 200; MedicalAppointment (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /appointments/{id}` → 204; MedicalAppointment (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /appointments/{id}/links` → 200; AppointmentLink (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /appointments/{id}/links` → 201; AppointmentLink (projeção autorizada). Sessão e permissão obrigatórias.

## T17
- `GET /vaccinations` → 200; VaccinationRecord (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /vaccinations` → 201; VaccinationRecord (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /vaccinations/{id}` → 200; VaccinationRecord (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /vaccinations/{id}` → 200; VaccinationRecord (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /vaccinations/{id}` → 204; VaccinationRecord (projeção autorizada). Sessão e permissão obrigatórias.

## T18
- `GET /symptoms` → 200; SymptomEntry (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /symptoms` → 201; SymptomEntry (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /symptoms/{id}` → 200; SymptomEntry (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /symptoms/{id}` → 200; SymptomEntry (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /symptoms/{id}` → 204; SymptomEntry (projeção autorizada). Sessão e permissão obrigatórias.

## T19
- `GET /activities/types` → 200; ActivityType (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /activities/types` → 201; ActivityType (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /activities/sessions` → 200; ActivitySession (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /activities/sessions` → 201; ActivitySession (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /activities/sessions/{id}` → 200; ActivitySession (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /activities/sessions/{id}` → 200; ActivitySession (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /activities/sessions/{id}` → 204; ActivitySession (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /exercises` → 200; Exercise (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /exercises` → 201; Exercise (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /workout-plans` → 200; WorkoutPlan (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /workout-plans` → 201; WorkoutPlan (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /workout-plans/{id}` → 200; WorkoutPlan (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /workout-plans/{id}` → 200; WorkoutPlan (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /workout-plans/{id}` → 204; WorkoutPlan (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /workout-plans/{id}/exercises` → 200; WorkoutExercise (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /workout-plans/{id}/exercises` → 201; WorkoutExercise (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /workout-sessions` → 200; WorkoutSession (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /workout-sessions` → 201; WorkoutSession (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /workout-sessions/{id}` → 200; WorkoutSession (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /workout-sessions/{id}` → 200; WorkoutSession (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /workout-sessions/{id}` → 204; WorkoutSession (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /workout-sessions/{id}/sets` → 200; ExerciseSet (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /workout-sessions/{id}/sets` → 201; ExerciseSet (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /activities/series` → 200; Sessão e permissão obrigatórias.

## T20
- `GET /sleep/sessions` → 200; SleepSession (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /sleep/sessions` → 201; SleepSession (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /sleep/sessions/{id}` → 200; SleepSession (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /sleep/sessions/{id}` → 200; SleepSession (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /sleep/sessions/{id}` → 204; SleepSession (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /sleep/sessions/{id}/interruptions` → 200; SleepInterruption (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /sleep/sessions/{id}/interruptions` → 201; SleepInterruption (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /wellness/entries` → 200; WellnessEntry (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /wellness/entries` → 201; WellnessEntry (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /wellness/entries/{id}` → 200; WellnessEntry (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /wellness/entries/{id}` → 200; WellnessEntry (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /wellness/entries/{id}` → 204; WellnessEntry (projeção autorizada). Sessão e permissão obrigatórias.

## T21
- `GET /calendar` → 200; Sessão e permissão obrigatórias.
- `GET /timeline` → 200; Sessão e permissão obrigatórias.

## T22
- `GET /reminders` → 200; Reminder (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /reminders` → 201; Reminder (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /reminders/{id}` → 200; Reminder (projeção autorizada). Sessão e permissão obrigatórias.
- `PATCH /reminders/{id}` → 200; Reminder (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /reminders/{id}` → 204; Reminder (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /reminders/occurrences/{id}/snooze` → 200; Sessão e permissão obrigatórias.
- `GET /notifications` → 200; Notification (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /notifications/{id}/read` → 200; Sessão e permissão obrigatórias.
- `GET /notifications/preferences` → 200; NotificationPreference (projeção autorizada). Sessão e permissão obrigatórias.
- `PUT /notifications/preferences` → 200; NotificationPreference (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /notifications/push` → 201; PushSubscription (projeção autorizada). Sessão e permissão obrigatórias.
- `DELETE /notifications/push/{id}` → 204; PushSubscription (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /alerts` → 200; AlertEvent (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /alerts/{id}/acknowledge` → 200; Sessão e permissão obrigatórias.

## T23
- `GET /emergency-card` → 200; EmergencyCard (projeção autorizada). Sessão e permissão obrigatórias.
- `PUT /emergency-card` → 200; EmergencyCard (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /shares` → 200; ShareGrant (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /shares` → 201; ShareGrant (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /shares/{id}/revoke` → 200; Sessão e permissão obrigatórias.
- `GET /public/share/{token}` → 200; Público controlado.

## T24
- `GET /imports` → 200; ImportJob (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /imports` → 201; ImportJob (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /imports/{id}` → 200; ImportJob (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /imports/{id}/preview` → 200; Sessão e permissão obrigatórias.
- `POST /imports/{id}/confirm` → 202; Sessão e permissão obrigatórias.
- `GET /imports/templates/{module}` → 200; Sessão e permissão obrigatórias.
- `GET /exports` → 200; ExportJob (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /exports` → 202; ExportJob (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /exports/{id}` → 200; ExportJob (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /exports/{id}/download` → 200; Sessão e permissão obrigatórias.

## T25
- `POST /analytics/correlation` → 200; Sessão e permissão obrigatórias.
- `POST /analytics/trends` → 200; Sessão e permissão obrigatórias.

## T26
- `GET /reports` → 200; ReportJob (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /reports` → 202; ReportJob (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /reports/{id}` → 200; ReportJob (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /reports/{id}/download` → 200; Sessão e permissão obrigatórias.

## T27
- `GET /admin/users` → 200; Sessão e permissão obrigatórias.
- `PATCH /admin/users/{id}/status` → 200; Sessão e permissão obrigatórias.
- `PATCH /admin/users/{id}/role` → 200; Sessão e permissão obrigatórias.
- `PUT /admin/users/{id}/quota` → 200; Sessão e permissão obrigatórias.
- `GET /admin/jobs` → 200; Sessão e permissão obrigatórias.
- `GET /admin/audit` → 200; Sessão e permissão obrigatórias.
- `GET /admin/metrics` → 200; Sessão e permissão obrigatórias.
- `GET /admin/food-sources` → 200; FoodSource (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /admin/food-sources` → 201; FoodSource (projeção autorizada). Sessão e permissão obrigatórias.
- `GET /privacy/deletion` → 200; DeletionRequest (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /privacy/deletion` → 200; DeletionRequest (projeção autorizada). Sessão e permissão obrigatórias.
- `POST /privacy/deletion/{id}/confirm` → 200; Sessão e permissão obrigatórias.

## T28
- `POST /sync/mutations` → 200; Sessão e permissão obrigatórias.

## T29
- `GET /health/live` → 200; Público controlado.
- `GET /health/ready` → 200; Público controlado.
## Operações especiais e payloads
- Login/register/reset: resposta genérica para evitar enumeração; verificação e reset token de uso único, armazenado como hash, expirável; cookies emitidos só por backend. OAuth callback redireciona para rota local allowlisted; no token em URL; validar audience, issuer, state e nonce. Me: id, display_name, locale, timezone, capabilities; nunca hashes.
- Upload multipart file/category → document id, status de scan; download POST → URL assinada curta. Quarentena não disponibiliza conteúdo.
- Séries: query metric/context/from/to/group_by; retorno {unit,points:[{at,value,n}],missing,source}; síntese preserva método e não preenche lacunas com zero. Timeline/calendar: {results:[{id,kind,occurred_at,label,resource_id,status}],next}. Dashboard: widgets com value,unit,as_of,missing.
- Catálogo código de barras: {candidates:[Food],source}; nenhum candidato → lista vazia e entrada manual. Não consultar códigos enviando identidade.
- Import job: preview com checksum, contagens, erros (row_number,field,code); confirm recebe checksum e valida novamente. Export/report: job id/status, polling GET; download quando ready; notificar sem dados clínicos.
- Compartilhar retorna o token apenas na criação; GET público retorna somente snapshot selecionado, nunca grant interno. Revogar invalida imediatamente; sem URL pública de arquivo permanente. GET expirado/revogado → 404.
- Correlação retorna n, coefficient (null se impraticável), method, alignment, missing, warnings; tendência retorna pontos e método, janela, amostra; datas e pares reais explicitados. Não confundir cálculo com interpretação clínica.
- Sync envia até 50 mutações ordenadas, resultado por mutação com status/id/version. Repetir mesmo UUID+hash retorna receipt; UUID com outro payload → 409. Atualização exige base_version.
- Admin users: somente metadados de conta, role e quota; nenhum serializer de perfil/saúde. Não permitir autoelevação ou remover último administrador; mudanças exigem reautenticação e auditoria.
- Endpoints de ação sem payload usam corpo vazio; arquivos, projeções, campos de obrigatoriedade de criação e enums de domínio devem ter schema refinado na tarefa dona antes de implementar, com testes de contrato. OpenAPI é baseline, não afirma cobertura integral de todos os DTO de ação.
