"use client"

import { useRouter } from "next/navigation"
import { useEffect } from "react"

import { PageSkeleton } from "@/components/page-skeleton"
import { RequestError } from "@/components/request-error"
import { errorMessage } from "@/lib/api/errors"

import { homeFor, useMe } from "./use-session"

export function HomeRedirect() {
  const router = useRouter()
  const me = useMe()
  const target =
    me.data === null ? "/login" : me.data ? homeFor(me.data.role) : null

  useEffect(() => {
    if (target) router.replace(target)
  }, [target, router])

  if (me.isError) {
    return (
      <main className="mx-auto w-full max-w-2xl px-4 py-8 sm:px-6">
        <RequestError
          title="Couldn't load your account"
          message={errorMessage(me.error)}
          onRetry={() => void me.refetch()}
        />
      </main>
    )
  }
  return <PageSkeleton />
}
