"use client"

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"

import { api } from "@/lib/api/client"
import { toApiError } from "@/lib/api/errors"
import type { CheckinDetail, Draft, DraftAnswers } from "@/lib/api/types"

const draftKey = ["draft"] as const
const checkinsKey = ["checkins"] as const
const checkinKey = (id: string) => ["checkin", id] as const

export function useDraft() {
  return useQuery({
    queryKey: draftKey,
    queryFn: async (): Promise<Draft | null> => {
      const { data, error, response } = await api.GET("/api/checkins/draft")
      if (data === undefined) throw toApiError(response, error)
      return data.draft
    },
  })
}

export type SaveSource = "auto" | "manual"

export function useSaveDraft() {
  const queryClient = useQueryClient()
  return useMutation({
    // One scope: saves run one at a time, in order, so a stale response can
    // never overwrite a newer answer.
    scope: { id: "draft" },
    mutationFn: async ({
      answers,
    }: {
      answers: DraftAnswers
      source: SaveSource
    }): Promise<Draft> => {
      const { data, error, response } = await api.PUT("/api/checkins/draft", {
        body: answers,
      })
      if (data === undefined) throw toApiError(response, error)
      return data
    },
    onSuccess: (draft) => queryClient.setQueryData(draftKey, draft),
  })
}

export function useSubmitDraft() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (): Promise<CheckinDetail> => {
      const { data, error, response } = await api.POST(
        "/api/checkins/draft/submit"
      )
      if (data === undefined) throw toApiError(response, error)
      return data
    },
    onSuccess: (checkin) => {
      queryClient.setQueryData(draftKey, null)
      queryClient.setQueryData(checkinKey(checkin.id), checkin)
      void queryClient.invalidateQueries({ queryKey: checkinsKey })
    },
  })
}

export function useCheckins() {
  return useQuery({
    queryKey: checkinsKey,
    queryFn: async () => {
      const { data, error, response } = await api.GET("/api/checkins")
      if (data === undefined) throw toApiError(response, error)
      return data
    },
  })
}

export function useCheckin(id: string) {
  return useQuery({
    queryKey: checkinKey(id),
    queryFn: async () => {
      const { data, error, response } = await api.GET(
        "/api/checkins/{checkin_id}",
        { params: { path: { checkin_id: id } } }
      )
      if (data === undefined) throw toApiError(response, error)
      return data
    },
  })
}
