"use client";

import { ServiceUnavailable } from "@/components/service-unavailable";

export default function Error({ reset }: { error: Error & { digest?: string }; reset: () => void }) {
  return <ServiceUnavailable onRetry={reset} />;
}
