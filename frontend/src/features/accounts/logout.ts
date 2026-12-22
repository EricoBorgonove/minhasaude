"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useRouter } from "next/navigation";

import { accountsApi } from "./api";

/**
 * Durante o logout o 401 esperado não deve virar redirecionamento "sessão perdida"
 * (/login?next=…). A marca vale até a próxima montagem da área logada.
 */
let leaving = false;
export const isLeaving = () => leaving;
export const resetLeaving = () => {
  leaving = false;
};

export function useLogout() {
  const router = useRouter();
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: accountsApi.logout,
    onMutate: () => {
      leaving = true;
    },
    onSettled: () => {
      router.replace("/login");
      queryClient.clear();
    },
  });
}
