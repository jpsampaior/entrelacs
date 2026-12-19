"use client"

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"

import { api } from "@/lib/api/client"
import { toApiError } from "@/lib/api/errors"
import type { LoginRequest, Me, UserRole } from "@/lib/api/types"

export const meQueryKey = ["me"] as const

export function homeFor(role: UserRole): string {
  return role === "hr" ? "/reports" : "/checkin"
}

// null means "signed out": a 401 here is an answer, not a failure.
export function useMe() {
  return useQuery({
    queryKey: meQueryKey,
    queryFn: async (): Promise<Me | null> => {
      const { data, error, response } = await api.GET("/api/auth/me")
      if (response.status === 401) return null
      if (data === undefined) throw toApiError(response, error)
      return data
    },
  })
}

export function useLogin() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (body: LoginRequest): Promise<Me> => {
      const { data, error, response } = await api.POST("/api/auth/login", {
        body,
      })
      if (data === undefined) throw toApiError(response, error)
      return data
    },
    onSuccess: (me) => queryClient.setQueryData(meQueryKey, me),
  })
}

export function useLogout() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (): Promise<void> => {
      const { error, response } = await api.POST("/api/auth/logout")
      if (!response.ok) throw toApiError(response, error)
    },
    onSuccess: () => {
      // Keep the ["me"] query itself: the route guards observe it.
      queryClient.setQueryData(meQueryKey, null)
      queryClient.removeQueries({
        predicate: (query) => query.queryKey[0] !== meQueryKey[0],
      })
    },
  })
}
