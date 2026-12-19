"use client"

import { Loader2, LogOut } from "lucide-react"
import type { ReactNode } from "react"
import { toast } from "sonner"

import { Wordmark } from "@/components/wordmark"
import { Button } from "@/components/ui/button"
import { useLogout } from "@/features/auth/use-session"
import { errorMessage } from "@/lib/api/errors"
import type { Me } from "@/lib/api/types"
import { cn } from "@/lib/utils"

const roleLabels = { employee: "Employee", hr: "HR" }

export function AppShell({
  me,
  wide,
  children,
}: {
  me: Me
  wide: boolean
  children: ReactNode
}) {
  const logout = useLogout()

  return (
    <>
      <header className="bg-primary text-primary-foreground">
        <div
          className={cn(
            "mx-auto flex w-full items-center justify-between gap-4 px-4 py-3 sm:px-6",
            wide ? "max-w-5xl" : "max-w-2xl"
          )}
        >
          <Wordmark tone="inverse" />
          <div className="flex items-center gap-3">
            <p className="text-right text-sm">
              <span className="block font-medium">{me.fullName}</span>
              <span className="block">{roleLabels[me.role]}</span>
            </p>
            <Button
              variant="secondary"
              disabled={logout.isPending}
              aria-busy={logout.isPending}
              onClick={() =>
                logout.mutate(undefined, {
                  onError: (error) => toast.error(errorMessage(error)),
                })
              }
            >
              {logout.isPending ? (
                <Loader2 className="animate-spin" aria-hidden />
              ) : (
                <LogOut aria-hidden />
              )}
              Sign out
            </Button>
          </div>
        </div>
      </header>
      <main
        className={cn(
          "mx-auto flex w-full flex-col gap-6 px-4 py-8 sm:px-6",
          wide ? "max-w-5xl" : "max-w-2xl"
        )}
      >
        {children}
      </main>
    </>
  )
}
