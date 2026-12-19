"use client"

import { ChevronRight } from "lucide-react"
import Link from "next/link"

import { RequestError } from "@/components/request-error"
import { buttonVariants } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { Skeleton } from "@/components/ui/skeleton"
import { errorMessage } from "@/lib/api/errors"
import { formatDateTime } from "@/lib/format"

import { useCheckins } from "./use-checkins"

export function CheckinHistory() {
  const checkins = useCheckins()

  return (
    <>
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div className="flex flex-col gap-2">
          <h1 className="text-3xl font-bold tracking-tight text-heading">
            Past check-ins
          </h1>
          <p className="text-muted-foreground">
            Your submitted check-ins, newest first.
          </p>
        </div>
        <Link href="/checkin" className={buttonVariants()}>
          Go to check-in
        </Link>
      </div>
      {checkins.isPending && (
        <Skeleton className="h-48 w-full" aria-busy="true" />
      )}
      {checkins.isError && (
        <RequestError
          title="Couldn't load your check-ins"
          message={errorMessage(checkins.error)}
          onRetry={() => void checkins.refetch()}
        />
      )}
      {checkins.isSuccess && checkins.data.length === 0 && (
        <Card>
          <CardContent className="flex flex-col items-start gap-4 py-4">
            <p className="text-base">You have not submitted a check-in yet.</p>
            <Link href="/checkin" className={buttonVariants()}>
              Start check-in
            </Link>
          </CardContent>
        </Card>
      )}
      {checkins.isSuccess && checkins.data.length > 0 && (
        <Card className="gap-0 py-0">
          <ul className="divide-y">
            {checkins.data.map((checkin) => (
              <li key={checkin.id}>
                <Link
                  href={`/checkins/${checkin.id}`}
                  className="group grid grid-cols-2 items-center gap-x-6 gap-y-3 px-5 py-4 text-base transition-colors outline-none hover:bg-surface focus-visible:ring-3 focus-visible:ring-ring focus-visible:ring-inset sm:flex sm:px-6"
                >
                  <span className="text-muted-foreground sm:w-48">
                    {formatDateTime(checkin.submittedAt)}
                  </span>
                  <span className="col-span-2 row-start-2 flex flex-1 items-center gap-4">
                    <strong className="w-36 shrink-0 text-heading tabular-nums">
                      Score {checkin.score.toFixed(1)} / 100
                    </strong>
                    <span
                      className="h-1.5 flex-1 overflow-hidden rounded-full bg-muted"
                      aria-hidden
                    >
                      <span
                        className="block h-full rounded-full bg-primary"
                        style={{ width: `${checkin.score}%` }}
                      />
                    </span>
                  </span>
                  <span className="flex items-center justify-end gap-1 font-semibold text-heading group-hover:text-brand-strong">
                    View
                    <ChevronRight className="size-4" aria-hidden />
                  </span>
                </Link>
              </li>
            ))}
          </ul>
        </Card>
      )}
    </>
  )
}
