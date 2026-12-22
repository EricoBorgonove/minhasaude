"use client";

import { useMutation, useQuery, useQueryClient, type UseQueryResult } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { ApiError } from "@/lib/http";
import { formatDateTime, t } from "@/lib/i18n";

import { accountKeys, accountsApi, type SessionPage } from "../api";
import { errorMessage } from "../errors";

const isUnauthorized = (error: unknown) => error instanceof ApiError && error.status === 401;

export function SessionsPanel() {
  const router = useRouter();
  const queryClient = useQueryClient();
  const me = useQuery({ queryKey: accountKeys.me, queryFn: accountsApi.me, retry: false });
  const sessions = useQuery({
    queryKey: accountKeys.sessions,
    queryFn: accountsApi.sessions,
    enabled: me.isSuccess,
    retry: false,
  });
  const logout = useMutation({
    mutationFn: accountsApi.logout,
    onSettled: () => {
      router.replace("/login");
      queryClient.clear();
    },
  });
  // Depois de pedir logout, o 401 esperado não deve redirecionar para /login?next=… (corrida com o logout).
  const leaving = !logout.isIdle;
  const unauthorized = !leaving && (isUnauthorized(me.error) || isUnauthorized(sessions.error));

  useEffect(() => {
    // Sessão ausente ou revogada em outro dispositivo: volta ao login sem manter dados em memória.
    if (unauthorized) {
      queryClient.clear();
      router.replace("/login?next=/settings/sessions");
    }
  }, [unauthorized, queryClient, router]);

  if (me.isPending || unauthorized || logout.isSuccess || (leaving && !me.data)) {
    return <p role="status">{t("common.loading")}</p>;
  }
  if (!me.data) return <Alert tone="error">{errorMessage(me.error)}</Alert>;

  return (
    <div className="flex flex-col gap-6">
      <p className="text-sm text-muted">
        {t("sessions.signedInAs")} <span className="font-medium text-foreground">{me.data.email}</span>
      </p>
      {!me.data.email_verified ? <UnverifiedNotice /> : null}
      <SessionList query={sessions} />
      <div>
        <Button variant="secondary" onClick={() => logout.mutate()} disabled={logout.isPending}>
          {logout.isPending ? t("sessions.loggingOut") : t("sessions.logout")}
        </Button>
      </div>
    </div>
  );
}

function SessionList({ query }: { query: UseQueryResult<SessionPage> }) {
  const [confirming, setConfirming] = useState<string | null>(null);
  const queryClient = useQueryClient();
  const revoke = useMutation({
    mutationFn: accountsApi.revokeSession,
    onSuccess: () => {
      setConfirming(null);
      return queryClient.invalidateQueries({ queryKey: accountKeys.sessions });
    },
  });

  if (query.isPending) return <p role="status">{t("common.loading")}</p>;
  if (query.isError) {
    return (
      <div className="flex flex-col gap-3">
        <Alert tone="error">{t("sessions.loadError")}</Alert>
        <div>
          <Button variant="secondary" onClick={() => query.refetch()}>
            {t("sessions.retry")}
          </Button>
        </div>
      </div>
    );
  }

  const others = query.data.results.filter((s) => !s.current);
  return (
    <section aria-labelledby="sessions-list-title" className="flex flex-col gap-3">
      <h2 id="sessions-list-title" className="sr-only">
        {t("sessions.title")}
      </h2>
      {revoke.isSuccess ? <Alert tone="success">{t("sessions.revoked")}</Alert> : null}
      {revoke.isError ? <Alert tone="error">{errorMessage(revoke.error)}</Alert> : null}
      <ul className="flex flex-col gap-3">
        {query.data.results.map((session) => (
          <li key={session.id} className="rounded-lg border border-border bg-surface p-4">
            <div className="flex flex-wrap items-center gap-2">
              <span className="font-medium">{session.device_label}</span>
              {session.current ? (
                <span className="rounded-md border border-accent px-2 py-0.5 text-xs font-medium text-accent">
                  {t("sessions.current")}
                </span>
              ) : null}
            </div>
            <dl className="mt-2 grid grid-cols-[auto_1fr] gap-x-3 gap-y-1 text-sm text-muted">
              <dt>{t("sessions.lastSeen")}</dt>
              <dd>{formatDateTime(session.last_seen_at)}</dd>
              <dt>{t("sessions.createdAt")}</dt>
              <dd>{formatDateTime(session.created_at)}</dd>
              <dt>{t("sessions.expiresAt")}</dt>
              <dd>{formatDateTime(session.expires_at)}</dd>
            </dl>
            {session.current ? null : confirming === session.id ? (
              <div className="mt-3 flex flex-wrap gap-2">
                <Button
                  variant="destructive"
                  onClick={() => revoke.mutate(session.id)}
                  disabled={revoke.isPending}
                  aria-label={`${t("sessions.revokeConfirm")}: ${session.device_label}`}
                >
                  {t("sessions.revokeConfirm")}
                </Button>
                <Button variant="secondary" onClick={() => setConfirming(null)}>
                  {t("common.cancel")}
                </Button>
              </div>
            ) : (
              <div className="mt-3">
                <Button
                  variant="secondary"
                  onClick={() => setConfirming(session.id)}
                  aria-label={`${t("sessions.revoke")}: ${session.device_label}`}
                >
                  {t("sessions.revoke")}
                </Button>
              </div>
            )}
          </li>
        ))}
      </ul>
      {others.length === 0 ? <p className="text-sm text-muted">{t("sessions.empty")}</p> : null}
    </section>
  );
}

function UnverifiedNotice() {
  const resend = useMutation({ mutationFn: accountsApi.resendVerification });
  return (
    <Alert tone="warning">
      <p className="font-semibold">{t("unverified.title")}</p>
      <p className="mt-1">{t("unverified.body")}</p>
      {resend.isSuccess ? <p className="mt-2">{t("unverified.sent")}</p> : null}
      {resend.isError ? <p className="mt-2 text-danger">{errorMessage(resend.error)}</p> : null}
      <Button variant="link" className="mt-2" onClick={() => resend.mutate()} disabled={resend.isPending}>
        {resend.isPending ? t("unverified.resending") : t("unverified.resend")}
      </Button>
    </Alert>
  );
}

