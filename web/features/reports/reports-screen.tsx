"use client"

import { Info } from "lucide-react"
import { usePathname, useRouter, useSearchParams } from "next/navigation"
import type { ReactNode } from "react"

import { RequestError } from "@/components/request-error"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { Skeleton } from "@/components/ui/skeleton"
import { errorMessage } from "@/lib/api/errors"
import type { ReportSummary } from "@/lib/api/types"
import { formatMonth } from "@/lib/format"

import { useSummary, useTeams } from "./use-reports"

const ALL = "all"

export function ReportsScreen() {
  const router = useRouter()
  const pathname = usePathname()
  const teamId = useSearchParams().get("team")
  const teams = useTeams()
  const summary = useSummary(teamId)

  const selectTeam = (value: string) => {
    // The team lives in the URL, so a reload or a shared link keeps it.
    router.replace(value === ALL ? pathname : `${pathname}?team=${value}`, {
      scroll: false,
    })
  }

  const items = [
    { value: ALL, label: "All teams" },
    ...(teams.data ?? []).map((team) => ({ value: team.id, label: team.name })),
  ]

  return (
    <>
      <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div className="flex flex-col gap-1">
          <h1 className="text-2xl font-bold tracking-tight text-heading">
            Wellbeing overview
          </h1>
          <p className="text-sm text-muted-foreground">
            {summary.data
              ? `${summary.data.scope.name} · ${formatMonth(summary.data.reportingMonth)}`
              : "Reporting month"}
          </p>
        </div>
        <div className="flex flex-col gap-2">
          <span id="team-filter-label" className="text-sm font-medium">
            Team
          </span>
          <Select
            items={items}
            value={teamId ?? ALL}
            onValueChange={(value) => {
              if (typeof value === "string") selectTeam(value)
            }}
            disabled={!teams.isSuccess}
          >
            <SelectTrigger
              aria-labelledby="team-filter-label"
              className="w-full sm:w-56"
            >
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              {items.map((item) => (
                <SelectItem key={item.value} value={item.value}>
                  {item.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
      </div>

      {teams.isError && (
        <RequestError
          title="Couldn't load the team list"
          message={errorMessage(teams.error)}
          onRetry={() => void teams.refetch()}
        />
      )}
      {summary.isPending && (
        <div className="grid grid-cols-1 gap-6 sm:grid-cols-3" aria-busy="true">
          <Skeleton className="h-36" />
          <Skeleton className="h-36" />
          <Skeleton className="h-36" />
        </div>
      )}
      {summary.isError && (
        <RequestError
          title="Couldn't load the report"
          message={errorMessage(summary.error)}
          onRetry={() => void summary.refetch()}
        />
      )}
      {summary.isSuccess && (
        <Metrics summary={summary.data} updating={summary.isPlaceholderData} />
      )}
    </>
  )
}

function Metrics({
  summary,
  updating,
}: {
  summary: ReportSummary
  updating: boolean
}) {
  const noEmployees = summary.eligibleEmployees === 0

  return (
    <section
      aria-label="Report metrics"
      aria-busy={updating}
      className="flex flex-col gap-6 transition-opacity data-[updating=true]:opacity-60"
      data-updating={updating}
    >
      <div className="grid grid-cols-1 gap-6 sm:grid-cols-3">
        <MetricCard title="Average score">
          {summary.averageScore === null ? (
            <Notice>
              {noEmployees
                ? "No eligible employees"
                : "Insufficient responses (fewer than 5)"}
            </Notice>
          ) : (
            <MetricValue value={summary.averageScore.toFixed(1)} unit="/ 100" />
          )}
        </MetricCard>
        <MetricCard title="Respondents">
          <MetricValue
            value={String(summary.respondents)}
            unit={`of ${summary.eligibleEmployees}`}
          />
        </MetricCard>
        <MetricCard title="Participation">
          {summary.participationPercent === null ? (
            <Notice>No eligible employees</Notice>
          ) : (
            <MetricValue
              value={summary.participationPercent.toFixed(1)}
              unit="%"
            />
          )}
        </MetricCard>
      </div>
      <p className="text-sm text-muted-foreground">
        Each employee&apos;s latest check-in submitted this month counts once.
        Averages are shown only with at least 5 respondents.
      </p>
    </section>
  )
}

function MetricCard({
  title,
  children,
}: {
  title: string
  children: ReactNode
}) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>
          <h2>{title}</h2>
        </CardTitle>
      </CardHeader>
      <CardContent>{children}</CardContent>
    </Card>
  )
}

function MetricValue({ value, unit }: { value: string; unit: string }) {
  return (
    <p className="flex items-baseline gap-2">
      <span className="font-display text-5xl font-semibold text-heading tabular-nums">
        {value}
      </span>
      <span className="text-muted-foreground">{unit}</span>
    </p>
  )
}

function Notice({ children }: { children: ReactNode }) {
  return (
    <p className="flex items-start gap-2 rounded-lg bg-info-soft p-3 text-sm text-heading">
      <Info className="mt-0.5 size-4 shrink-0" aria-hidden />
      {children}
    </p>
  )
}
