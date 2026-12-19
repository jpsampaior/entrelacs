"use client"

import { Loader2, LogOut } from "lucide-react"
import Link from "next/link"
import { usePathname } from "next/navigation"
import type { ReactNode } from "react"
import { toast } from "sonner"

import { Logo } from "@/components/logo"
import { Button } from "@/components/ui/button"
import { homeFor, useLogout } from "@/features/auth/use-session"
import { errorMessage } from "@/lib/api/errors"
import type { Me } from "@/lib/api/types"
import { cn } from "@/lib/utils"

const roleLabels = { employee: "Employee", hr: "HR" }

const navItems = {
  employee: [
    { href: "/checkin", label: "Check-in", match: /^\/checkin$/ },
    { href: "/checkins", label: "Past check-ins", match: /^\/checkins/ },
  ],
  hr: [{ href: "/reports", label: "Overview", match: /^\/reports/ }],
}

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
  const pathname = usePathname()
  const items = navItems[me.role]
  const width = wide ? "max-w-5xl" : "max-w-3xl"

  const nav = (className: string) => (
    <nav aria-label="Main" className={className}>
      {items.map((item) => (
        <Link
          key={item.href}
          href={item.href}
          aria-current={item.match.test(pathname) ? "page" : undefined}
          className="flex flex-1 items-center justify-center border-b-2 border-transparent px-3 text-sm font-medium text-on-navy-muted transition-colors hover:text-on-navy aria-[current=page]:border-brand-on-navy aria-[current=page]:text-on-navy sm:flex-none"
        >
          {item.label}
        </Link>
      ))}
    </nav>
  )

  return (
    <>
      <header className="bg-primary text-on-navy">
        <div
          className={cn(
            "mx-auto flex min-h-16 w-full items-center gap-6 px-4 sm:px-6",
            width
          )}
        >
          <Link
            href={homeFor(me.role)}
            className="shrink-0 rounded-sm outline-none focus-visible:ring-3 focus-visible:ring-ring"
          >
            <Logo className="h-7 w-auto" />
          </Link>
          {nav("hidden self-stretch sm:flex")}
          <div className="ml-auto flex items-center gap-3">
            <p className="hidden text-right text-sm leading-tight sm:block">
              <span className="block font-medium">{me.fullName}</span>
              <span className="block text-on-navy-muted">
                {roleLabels[me.role]}
              </span>
            </p>
            <Button
              variant="inverse"
              size="lg"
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
        {items.length > 1 &&
          nav("flex min-h-11 border-t border-navy-line sm:hidden")}
      </header>
      <main
        className={cn(
          "mx-auto flex w-full flex-col gap-6 px-4 py-8 sm:px-6",
          width
        )}
      >
        {children}
      </main>
    </>
  )
}
