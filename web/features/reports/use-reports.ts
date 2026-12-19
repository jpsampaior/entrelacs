"use client"

import { keepPreviousData, useQuery } from "@tanstack/react-query"

import { api } from "@/lib/api/client"
import { toApiError } from "@/lib/api/errors"

export function useTeams() {
  return useQuery({
    queryKey: ["teams"],
    queryFn: async () => {
      const { data, error, response } = await api.GET("/api/reports/teams")
      if (data === undefined) throw toApiError(response, error)
      return data
    },
  })
}

export function useSummary(teamId: string | null) {
  return useQuery({
    queryKey: ["summary", teamId ?? "org"],
    queryFn: async () => {
      const { data, error, response } = await api.GET("/api/reports/summary", {
        params: { query: teamId ? { teamId } : {} },
      })
      if (data === undefined) throw toApiError(response, error)
      return data
    },
    // Keep the previous numbers on screen while another team loads.
    placeholderData: keepPreviousData,
  })
}
