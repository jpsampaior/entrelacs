"use client"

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
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-bold tracking-tight text-heading">
          Past check-ins
        </h1>
        <Link href="/checkin" className={buttonVariants()}>
          Go to check-in
        </Link>
      </div>
      {checkins.isPending && (
        <div className="flex flex-col gap-3" aria-busy="true">
          <Skeleton className="h-16 w-full" />
          <Skeleton className="h-16 w-full" />
        </div>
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
          <CardContent className="flex flex-col items-start gap-3">
            <p>You have not submitted a check-in yet.</p>
            <Link href="/checkin" className={buttonVariants()}>
              Start check-in
            </Link>
          </CardContent>
        </Card>
      )}
      {checkins.isSuccess && checkins.data.length > 0 && (
        <ul className="flex flex-col gap-3">
          {checkins.data.map((checkin) => (
            <li key={checkin.id}>
              <Card>
                <CardContent className="flex items-center justify-between gap-4">
                  <div className="flex flex-col">
                    <span className="text-sm text-muted-foreground">
                      {formatDateTime(checkin.submittedAt)}
                    </span>
                    <span className="font-medium text-heading tabular-nums">
                      Score {checkin.score.toFixed(1)} / 100
                    </span>
                  </div>
                  <Link
                    href={`/checkins/${checkin.id}`}
                    className={buttonVariants({ variant: "outline" })}
                  >
                    View
                  </Link>
                </CardContent>
              </Card>
            </li>
          ))}
        </ul>
      )}
    </>
  )
}
