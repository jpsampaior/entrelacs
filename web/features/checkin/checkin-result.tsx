"use client"

import Link from "next/link"

import { RequestError } from "@/components/request-error"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { buttonVariants } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Skeleton } from "@/components/ui/skeleton"
import { ApiError, errorMessage } from "@/lib/api/errors"
import { formatDateTime } from "@/lib/format"

import { QUESTIONS } from "./questions"
import { useCheckin } from "./use-checkins"

export function CheckinResult({ id }: { id: string }) {
  const checkin = useCheckin(id)

  if (checkin.isPending) {
    return (
      <div className="flex flex-col gap-6" aria-busy="true">
        <Skeleton className="h-8 w-48" />
        <Skeleton className="h-40 w-full" />
        <Skeleton className="h-40 w-full" />
      </div>
    )
  }
  if (checkin.isError) {
    if (checkin.error instanceof ApiError && checkin.error.status === 404) {
      return (
        <Alert>
          <AlertDescription>
            This check-in was not found.{" "}
            <Link href="/checkins" className="text-primary underline">
              Back to your check-ins
            </Link>
          </AlertDescription>
        </Alert>
      )
    }
    return (
      <RequestError
        title="Couldn't load this check-in"
        message={errorMessage(checkin.error)}
        onRetry={() => void checkin.refetch()}
      />
    )
  }

  const result = checkin.data
  return (
    <>
      <div className="flex flex-col gap-2">
        <h1 className="text-2xl font-bold tracking-tight text-heading">
          Check-in result
        </h1>
        <p className="text-sm text-muted-foreground">
          Submitted {formatDateTime(result.submittedAt)}. Submitted check-ins
          cannot be edited.
        </p>
      </div>
      <Card>
        <CardHeader>
          <CardTitle>
            <h2>Your score</h2>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <p className="flex items-baseline gap-2">
            <span className="font-display text-5xl font-semibold text-heading tabular-nums">
              {result.score.toFixed(1)}
            </span>
            <span className="text-muted-foreground">/ 100</span>
          </p>
        </CardContent>
      </Card>
      <Card>
        <CardHeader>
          <CardTitle>
            <h2>Your answers</h2>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <dl className="flex flex-col gap-4">
            {QUESTIONS.map((question) => (
              <div
                key={question.key}
                className="flex items-start justify-between gap-4"
              >
                <dt className="text-sm">{question.text}</dt>
                <dd className="font-medium text-heading tabular-nums">
                  {result[question.key]} / 10
                </dd>
              </div>
            ))}
          </dl>
        </CardContent>
      </Card>
      <div className="flex flex-col gap-3 sm:flex-row">
        <Link href="/checkin" className={buttonVariants()}>
          Start a new check-in
        </Link>
        <Link
          href="/checkins"
          className={buttonVariants({ variant: "secondary" })}
        >
          View past check-ins
        </Link>
      </div>
    </>
  )
}
