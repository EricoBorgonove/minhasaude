"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useInfiniteQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { useForm, type FieldValues, type Path } from "react-hook-form";
import type { z } from "zod";

import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { FormField, SelectField, TextAreaField } from "@/components/ui/form-field";
import { applyFieldErrors, errorMessage } from "@/features/accounts/errors";
import { ApiError } from "@/lib/http";
import { t } from "@/lib/i18n";
import type { MessageKey } from "@/messages/pt-BR";

import { profileKeys, resourceApi } from "../api";

type Values = Record<string, string>;

export interface FieldDef {
  name: string;
  label: MessageKey;
  kind: "text" | "textarea" | "date" | "select" | "decimal" | "tel";
  options?: { value: string; label: MessageKey }[];
  hint?: MessageKey;
  optional?: boolean;
}

export interface ResourceConfig<T extends { id: string; version: number }> {
  path: string;
  title: MessageKey;
  empty: MessageKey;
  add: MessageKey;
  fields: FieldDef[];
  schema: z.ZodType<Values, Values>;
  defaults: Values;
  toPayload: (values: Values) => Record<string, unknown>;
  toValues: (item: T) => Values;
  summary: (item: T) => { title: string; details: string[] };
  /** Campo do servidor → campo do formulário, quando os nomes diferem (ex.: measured_at). */
  serverFieldMap?: Record<string, string>;
  notice?: MessageKey;
  limit?: number;
  /** Outras consultas afetadas (ex.: altura atual no perfil). */
  invalidates?: readonly unknown[][];
}

const isConflict = (e: unknown) => e instanceof ApiError && e.status === 409 && e.code === "version_conflict";

function fieldMap(config: ResourceConfig<never>) {
  const map: Record<string, string> = Object.fromEntries(config.fields.map((f) => [f.name, f.name]));
  return { ...map, ...config.serverFieldMap };
}

function RecordForm<T extends { id: string; version: number }>({
  config,
  initial,
  submitLabel,
  onSubmit,
  onCancel,
}: {
  config: ResourceConfig<T>;
  initial: Values;
  submitLabel: string;
  onSubmit: (values: Values) => Promise<unknown>;
  onCancel?: () => void;
}) {
  const form = useForm<Values>({ resolver: zodResolver(config.schema), defaultValues: initial });
  const [formError, setFormError] = useState<string | null>(null);
  const { errors, isSubmitting } = form.formState;

  const submit = form.handleSubmit(async (values) => {
    setFormError(null);
    try {
      await onSubmit(values);
      if (!onCancel) form.reset(config.defaults);
    } catch (error) {
      applyFieldErrors(error, form.setError, fieldMap(config as never) as Record<string, Path<FieldValues>>);
      setFormError(isConflict(error) ? t("common.conflict") : errorMessage(error));
    }
  });

  return (
    <form noValidate onSubmit={submit} className="flex flex-col gap-4">
      {formError ? <Alert tone="error">{formError}</Alert> : null}
      {config.fields.map((field) => {
        const label = `${t(field.label)}${field.optional ? ` ${t("common.optional")}` : ""}`;
        const common = { label, hint: field.hint ? t(field.hint) : undefined, error: errors[field.name]?.message };
        const reg = form.register(field.name);
        if (field.kind === "select") {
          const options = (field.options ?? []).map((o) => ({ value: o.value, label: t(o.label) }));
          return <SelectField key={field.name} options={options} {...common} {...reg} />;
        }
        if (field.kind === "textarea") return <TextAreaField key={field.name} {...common} {...reg} />;
        return (
          <FormField
            key={field.name}
            type={field.kind === "date" ? "date" : field.kind === "tel" ? "tel" : "text"}
            inputMode={field.kind === "decimal" ? "decimal" : undefined}
            autoComplete={field.kind === "tel" ? "tel" : "off"}
            {...common}
            {...reg}
          />
        );
      })}
      <div className="flex flex-wrap gap-2">
        <Button type="submit" disabled={isSubmitting}>
          {isSubmitting ? t("common.saving") : submitLabel}
        </Button>
        {onCancel ? (
          <Button variant="secondary" onClick={onCancel}>
            {t("common.cancel")}
          </Button>
        ) : null}
      </div>
    </form>
  );
}

export function ResourceSection<T extends { id: string; version: number }>({ config }: { config: ResourceConfig<T> }) {
  const api = resourceApi<T & { created_at: string; updated_at: string }>(config.path);
  const queryClient = useQueryClient();
  const key = profileKeys.list(config.path);
  const [editing, setEditing] = useState<string | null>(null);
  const [confirming, setConfirming] = useState<string | null>(null);
  const [status, setStatus] = useState<string | null>(null);
  const headingId = `section-${config.path.replace(/\W/g, "")}`;

  const query = useInfiniteQuery({
    queryKey: key,
    queryFn: ({ pageParam }) => api.list(pageParam),
    initialPageParam: null as string | null,
    getNextPageParam: (last) => last.next,
  });

  const refresh = async () => {
    await queryClient.invalidateQueries({ queryKey: key });
    for (const other of config.invalidates ?? []) await queryClient.invalidateQueries({ queryKey: other });
  };
  const afterError = async (error: unknown) => {
    if (isConflict(error)) await refresh();
    throw error;
  };

  const remove = useMutation({
    mutationFn: (item: T) => api.remove(item as never),
    onSuccess: async () => {
      setConfirming(null);
      setStatus(t("common.deleted"));
      await refresh();
    },
    onError: async (error) => {
      setConfirming(null);
      if (isConflict(error)) await refresh();
    },
  });

  const items = query.data?.pages.flatMap((page) => page.results) ?? [];
  const atLimit = config.limit !== undefined && items.length >= config.limit;

  return (
    <section aria-labelledby={headingId} className="flex flex-col gap-4 rounded-lg border border-border bg-surface p-5">
      <h2 id={headingId} className="text-lg font-semibold">
        {t(config.title)}
      </h2>
      {config.notice ? <p className="text-sm text-muted">{t(config.notice)}</p> : null}
      {status ? <Alert tone="success">{status}</Alert> : null}
      {remove.isError ? (
        <Alert tone="error">{isConflict(remove.error) ? t("common.conflict") : errorMessage(remove.error)}</Alert>
      ) : null}

      {query.isPending ? <p role="status">{t("common.loading")}</p> : null}
      {query.isError ? (
        <div className="flex flex-col gap-2">
          <Alert tone="error">{errorMessage(query.error)}</Alert>
          <div>
            <Button variant="secondary" onClick={() => query.refetch()}>
              {t("common.retry")}
            </Button>
          </div>
        </div>
      ) : null}
      {query.isSuccess && items.length === 0 ? <p className="text-muted">{t(config.empty)}</p> : null}

      {items.length > 0 ? (
        <ul className="flex flex-col gap-3">
          {items.map((item) => {
            const { title, details } = config.summary(item as T);
            return (
              <li key={item.id} className="rounded-md border border-border p-4">
                {editing === item.id ? (
                  <RecordForm
                    config={config}
                    initial={config.toValues(item as T)}
                    submitLabel={t("common.save")}
                    onCancel={() => setEditing(null)}
                    onSubmit={async (values) => {
                      try {
                        await api.update(item, config.toPayload(values));
                      } catch (error) {
                        await afterError(error);
                      }
                      setEditing(null);
                      setStatus(t("common.saved"));
                      await refresh();
                    }}
                  />
                ) : (
                  <>
                    <p className="font-medium break-words">{title}</p>
                    {details.length > 0 ? (
                      <ul className="mt-1 text-sm text-muted">
                        {details.map((detail) => (
                          <li key={detail} className="break-words">
                            {detail}
                          </li>
                        ))}
                      </ul>
                    ) : null}
                    <div className="mt-3 flex flex-wrap gap-2">
                      {confirming === item.id ? (
                        <>
                          <Button
                            variant="destructive"
                            disabled={remove.isPending}
                            onClick={() => remove.mutate(item as T)}
                            aria-label={`${t("common.deleteConfirm")}: ${title}`}
                          >
                            {t("common.deleteConfirm")}
                          </Button>
                          <Button variant="secondary" onClick={() => setConfirming(null)}>
                            {t("common.cancel")}
                          </Button>
                        </>
                      ) : (
                        <>
                          <Button
                            variant="secondary"
                            onClick={() => {
                              setStatus(null);
                              setEditing(item.id);
                            }}
                            aria-label={`${t("common.edit")}: ${title}`}
                          >
                            {t("common.edit")}
                          </Button>
                          <Button
                            variant="secondary"
                            onClick={() => {
                              setStatus(null);
                              setConfirming(item.id);
                            }}
                            aria-label={`${t("common.delete")}: ${title}`}
                          >
                            {t("common.delete")}
                          </Button>
                        </>
                      )}
                    </div>
                  </>
                )}
              </li>
            );
          })}
        </ul>
      ) : null}

      {query.hasNextPage ? (
        <div>
          <Button variant="secondary" onClick={() => query.fetchNextPage()} disabled={query.isFetchingNextPage}>
            {query.isFetchingNextPage ? t("common.loading") : t("common.loadMore")}
          </Button>
        </div>
      ) : null}

      {atLimit ? (
        <p className="text-sm text-muted">{t("contacts.limit").replace("{limit}", String(config.limit))}</p>
      ) : query.isSuccess ? (
        <details className="group rounded-md border border-dashed border-border p-4">
          <summary className="cursor-pointer font-medium text-accent">{t(config.add)}</summary>
          <div className="mt-4">
            <RecordForm
              config={config}
              initial={config.defaults}
              submitLabel={t("common.add")}
              onSubmit={async (values) => {
                await api.create(config.toPayload(values));
                setStatus(t("common.created"));
                // Sem aguardar: o formulário limpa já, antes de o titular começar o próximo registro.
                void refresh();
              }}
            />
          </div>
        </details>
      ) : null}
    </section>
  );
}
