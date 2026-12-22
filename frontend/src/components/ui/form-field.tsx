import * as React from "react";

import { cn } from "@/lib/utils";

interface FieldProps extends React.ComponentProps<"input"> {
  label: string;
  hint?: string;
  error?: string;
}

/** Campo com rótulo visível, dica e erro associados por aria-describedby. */
export const FormField = React.forwardRef<HTMLInputElement, FieldProps>(function FormField(
  { id, label, hint, error, className, ...props },
  ref,
) {
  const autoId = React.useId();
  const inputId = id ?? autoId;
  const hintId = hint ? `${inputId}-hint` : undefined;
  const errorId = error ? `${inputId}-error` : undefined;
  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={inputId} className="text-sm font-medium">
        {label}
      </label>
      <input
        ref={ref}
        id={inputId}
        aria-invalid={error ? true : undefined}
        aria-describedby={[hintId, errorId].filter(Boolean).join(" ") || undefined}
        className={cn(
          "min-h-11 rounded-md border bg-surface px-3 text-base text-foreground",
          "focus-visible:outline-2 focus-visible:outline-offset-1 focus-visible:outline-accent",
          error ? "border-danger" : "border-border",
          className,
        )}
        {...props}
      />
      {hint ? (
        <p id={hintId} className="text-sm text-muted">
          {hint}
        </p>
      ) : null}
      {error ? (
        <p id={errorId} className="text-sm text-danger">
          {error}
        </p>
      ) : null}
    </div>
  );
});

interface CheckboxProps extends React.ComponentProps<"input"> {
  label: React.ReactNode;
  error?: string;
}

export const CheckboxField = React.forwardRef<HTMLInputElement, CheckboxProps>(function CheckboxField(
  { id, label, error, ...props },
  ref,
) {
  const autoId = React.useId();
  const inputId = id ?? autoId;
  const errorId = error ? `${inputId}-error` : undefined;
  return (
    <div className="flex flex-col gap-1">
      <div className="flex items-start gap-3">
        <input
          ref={ref}
          id={inputId}
          type="checkbox"
          aria-invalid={error ? true : undefined}
          aria-describedby={errorId}
          className="mt-0.5 size-5 shrink-0 accent-[var(--accent)]"
          {...props}
        />
        <label htmlFor={inputId} className="text-sm">
          {label}
        </label>
      </div>
      {error ? (
        <p id={errorId} className="pl-8 text-sm text-danger">
          {error}
        </p>
      ) : null}
    </div>
  );
});

const CONTROL =
  "min-h-11 rounded-md border bg-surface px-3 text-base text-foreground focus-visible:outline-2 focus-visible:outline-offset-1 focus-visible:outline-accent";

function useDescribedBy(id: string | undefined, hint?: string, error?: string) {
  const autoId = React.useId();
  const inputId = id ?? autoId;
  const hintId = hint ? `${inputId}-hint` : undefined;
  const errorId = error ? `${inputId}-error` : undefined;
  return { inputId, hintId, errorId, describedBy: [hintId, errorId].filter(Boolean).join(" ") || undefined };
}

function FieldShell({
  inputId,
  label,
  hint,
  hintId,
  error,
  errorId,
  children,
}: {
  inputId: string;
  label: string;
  hint?: string;
  hintId?: string;
  error?: string;
  errorId?: string;
  children: React.ReactNode;
}) {
  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={inputId} className="text-sm font-medium">
        {label}
      </label>
      {children}
      {hint ? (
        <p id={hintId} className="text-sm text-muted">
          {hint}
        </p>
      ) : null}
      {error ? (
        <p id={errorId} className="text-sm text-danger">
          {error}
        </p>
      ) : null}
    </div>
  );
}

interface SelectProps extends React.ComponentProps<"select"> {
  label: string;
  hint?: string;
  error?: string;
  options: { value: string; label: string }[];
}

export const SelectField = React.forwardRef<HTMLSelectElement, SelectProps>(function SelectField(
  { id, label, hint, error, options, className, ...props },
  ref,
) {
  const ids = useDescribedBy(id, hint, error);
  return (
    <FieldShell label={label} hint={hint} error={error} {...ids}>
      <select
        ref={ref}
        id={ids.inputId}
        aria-invalid={error ? true : undefined}
        aria-describedby={ids.describedBy}
        className={cn(CONTROL, error ? "border-danger" : "border-border", className)}
        {...props}
      >
        {options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
    </FieldShell>
  );
});

interface TextAreaProps extends React.ComponentProps<"textarea"> {
  label: string;
  hint?: string;
  error?: string;
}

export const TextAreaField = React.forwardRef<HTMLTextAreaElement, TextAreaProps>(function TextAreaField(
  { id, label, hint, error, className, ...props },
  ref,
) {
  const ids = useDescribedBy(id, hint, error);
  return (
    <FieldShell label={label} hint={hint} error={error} {...ids}>
      <textarea
        ref={ref}
        id={ids.inputId}
        rows={3}
        aria-invalid={error ? true : undefined}
        aria-describedby={ids.describedBy}
        className={cn(CONTROL, "py-2", error ? "border-danger" : "border-border", className)}
        {...props}
      />
    </FieldShell>
  );
});
