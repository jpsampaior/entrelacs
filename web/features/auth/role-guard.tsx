"use client"

import { useRouter } from "next/navigation"
import { useEffect, type ReactNode } from "react"

import { AppShell } from "@/components/app-shell"
import { PageSkeleton } from "@/components/page-skeleton"
import { RequestError } from "@/components/request-error"
import { errorMessage } from "@/lib/api/errors"
import type { Me, UserRole } from "@/lib/api/types"

import { homeFor, useMe } from "./use-session"

function redirectTarget(me: Me | null | undefined, role: UserRole) {
  if (me === null) return "/login"
  if (me && me.role !== role) return homeFor(me.role)
  return null
}

// Navigation only: the API enforces every permission on its own.
export function RoleGuard({
  role,
  children,
}: {
  role: UserRole
  children: ReactNode
}) {
  const router = useRouter()
  const me = useMe()
  const target = redirectTarget(me.data, role)

  useEffect(() => {
    if (target) router.replace(target)
  }, [target, router])

  if (me.isError) {
    return (
      <main className="mx-auto w-full max-w-3xl px-4 py-8 sm:px-6">
        <RequestError
          title="Couldn't load your account"
          message={errorMessage(me.error)}
          onRetry={() => void me.refetch()}
        />
      </main>
    )
  }
  if (!me.data || target) return <PageSkeleton />

  return (
    <AppShell me={me.data} wide={role === "hr"}>
      {children}
    </AppShell>
  )
}
