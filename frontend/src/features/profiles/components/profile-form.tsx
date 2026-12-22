"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useEffect, useState } from "react";
import { useForm } from "react-hook-form";

import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { FormField, SelectField, TextAreaField } from "@/components/ui/form-field";
import { applyFieldErrors, errorMessage } from "@/features/accounts/errors";
import { ApiError } from "@/lib/http";
import { t } from "@/lib/i18n";

import { BLOOD_TYPES, profileApi, profileKeys, type BloodType, type HealthProfile } from "../api";
import { formatDate, formatDecimal, profileSchema, type ProfileValues } from "../schemas";

const toValues = (p: HealthProfile): ProfileValues => ({
  display_name: p.display_name,
  blood_type: p.blood_type ?? "",
  notes: p.notes ?? "",
});

export function ProfileForm() {
  const queryClient = useQueryClient();
  const profile = useQuery({ queryKey: profileKeys.profile, queryFn: profileApi.get });
  const form = useForm<ProfileValues>({
    resolver: zodResolver(profileSchema),
    defaultValues: { display_name: "", blood_type: "", notes: "" },
  });
  const [conflict, setConflict] = useState(false);
  const { reset } = form;
  const { errors, isDirty } = form.formState;

  useEffect(() => {
    if (profile.data) reset(toValues(profile.data));
  }, [profile.data, reset]);

  const save = useMutation({
    mutationFn: (values: ProfileValues) =>
      profileApi.update(profile.data!.version, {
        display_name: values.display_name.trim(),
        blood_type: (values.blood_type || null) as BloodType | null,
        notes: values.notes.trim() === "" ? null : values.notes,
      }),
    onMutate: () => setConflict(false),
    onSuccess: (updated) => queryClient.setQueryData(profileKeys.profile, updated),
    onError: async (error) => {
      applyFieldErrors(error, form.setError, { display_name: "display_name", blood_type: "blood_type", notes: "notes" });
      if (error instanceof ApiError && error.code === "version_conflict") {
        setConflict(true);
        await queryClient.invalidateQueries({ queryKey: profileKeys.profile });
      }
    },
  });

  if (profile.isPending) return <p role="status">{t("common.loading")}</p>;
  if (profile.isError) {
    return (
      <div className="flex flex-col gap-2">
        <Alert tone="error">{`${t("profile.loadError")} ${errorMessage(profile.error)}`}</Alert>
        <div>
          <Button variant="secondary" onClick={() => profile.refetch()}>
            {t("common.retry")}
          </Button>
        </div>
      </div>
    );
  }

  const data = profile.data;
  const bloodOptions = [
    { value: "", label: t("common.notInformed") },
    ...BLOOD_TYPES.map((value) => ({ value, label: value })),
  ];

  return (
    <section
      aria-labelledby="profile-basics"
      className="flex flex-col gap-4 rounded-lg border border-border bg-surface p-5"
    >
      <h2 id="profile-basics" className="text-lg font-semibold">
        {t("profile.basics")}
      </h2>
      <dl className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-1 text-sm">
        <dt className="text-muted">{t("profile.birthDate")}</dt>
        <dd>{formatDate(data.birth_date)}</dd>
        <dt className="text-muted">{t("profile.currentHeight")}</dt>
        <dd>{data.current_height_cm ? `${formatDecimal(data.current_height_cm)} cm` : t("common.notInformed")}</dd>
      </dl>
      <p className="text-sm text-muted">{t("profile.birthDateHint")}</p>
      {save.isSuccess && !isDirty ? <Alert tone="success">{t("common.saved")}</Alert> : null}
      {save.isError ? <Alert tone="error">{conflict ? t("common.conflict") : errorMessage(save.error)}</Alert> : null}
      <form noValidate className="flex flex-col gap-4" onSubmit={form.handleSubmit((v) => save.mutate(v))}>
        <FormField
          label={`${t("profile.displayName")} ${t("common.optional")}`}
          autoComplete="name"
          error={errors.display_name?.message}
          {...form.register("display_name")}
        />
        <SelectField
          label={t("profile.bloodType")}
          hint={t("profile.bloodTypeHint")}
          options={bloodOptions}
          error={errors.blood_type?.message}
          {...form.register("blood_type")}
        />
        <TextAreaField
          label={`${t("profile.notes")} ${t("common.optional")}`}
          error={errors.notes?.message}
          {...form.register("notes")}
        />
        <div>
          <Button type="submit" disabled={save.isPending}>
            {save.isPending ? t("common.saving") : t("common.save")}
          </Button>
        </div>
      </form>
    </section>
  );
}
