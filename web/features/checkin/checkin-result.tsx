"use client"

import Link from "next/link"

import { RequestError } from "@/components/request-error"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { buttonVariants } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { Skeleton } from "@/components/ui/skeleton"
import { ApiError, errorMessage } from "@/lib/api/errors"
import { formatDateTime } from "@/lib/format"

import { QUESTIONS } from "./questions"
import { useCheckin } from "./use-checkins"

const RING_RADIUS = 52
const RING_LENGTH = 2 * Math.PI * RING_RADIUS
const STEPS = Array.from({ length: 10 }, (_, index) => index + 1)

export function CheckinResult({ id }: { id: string }) {
  const checkin = useCheckin(id)

  if (checkin.isPending) {
    return (
      <div className="flex flex-col gap-6" aria-busy="true">
        <Skeleton className="h-8 w-48" />
        <Skeleton className="h-80 w-full" />
      </div>
    )
  }
  if (checkin.isError) {
    if (checkin.error instanceof ApiError && checkin.error.status === 404) {
      return (
        <Alert>
          <AlertDescription>
            This check-in was not found.{" "}
            <Link
              href="/checkins"
              className="font-medium text-heading underline decoration-brand underline-offset-4"
            >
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
        <h1 className="text-3xl font-bold tracking-tight text-heading">
          Check-in result
        </h1>
        <p className="text-muted-foreground">
          Submitted {formatDateTime(result.submittedAt)}. Submitted check-ins
          cannot be edited.
        </p>
      </div>
      <Card className="gap-0 py-0 md:grid md:grid-cols-5">
        <section
          aria-labelledby="score-title"
          className="flex flex-col items-center justify-center gap-4 bg-primary px-6 py-8 text-on-navy md:col-span-2"
        >
          <div className="relative size-44">
            <svg
              viewBox="0 0 120 120"
              className="size-full -rotate-90"
              aria-hidden
            >
              <circle
                cx="60"
                cy="60"
                r={RING_RADIUS}
                fill="none"
                strokeWidth="10"
                className="stroke-navy-line"
              />
              <circle
                cx="60"
                cy="60"
                r={RING_RADIUS}
                fill="none"
                strokeWidth="10"
                strokeLinecap="round"
                strokeDasharray={`${(result.score / 100) * RING_LENGTH} ${RING_LENGTH}`}
                className="stroke-brand-on-navy"
              />
            </svg>
            <p className="absolute inset-0 flex flex-col items-center justify-center">
              <span className="font-display text-5xl font-semibold tracking-tight text-on-navy tabular-nums">
                {result.score.toFixed(1)}
              </span>
              <span className="text-sm text-on-navy-muted">out of 100</span>
            </p>
          </div>
          <h2 id="score-title" className="text-sm text-on-navy-muted">
            Your score
          </h2>
        </section>
        <section
          aria-labelledby="answers-title"
          className="flex flex-col gap-5 p-6 sm:p-8 md:col-span-3"
        >
          <h2
            id="answers-title"
            className="text-xl font-bold tracking-tight text-heading"
          >
            Your answers
          </h2>
          <dl className="flex flex-col gap-5">
            {QUESTIONS.map((question) => (
              <div key={question.key} className="flex flex-col gap-2">
                <dt className="text-base">{question.text}</dt>
                <dd className="flex items-center gap-3">
                  <span className="grid flex-1 grid-cols-10 gap-1" aria-hidden>
                    {STEPS.map((step) => (
                      <span
                        key={step}
                        data-on={step <= result[question.key] ? "" : undefined}
                        className="h-2 rounded-xs bg-muted data-on:bg-primary"
                      />
                    ))}
                  </span>
                  <span className="w-14 text-right font-bold text-heading tabular-nums">
                    {result[question.key]} / 10
                  </span>
                </dd>
              </div>
            ))}
          </dl>
          <p className="border-t pt-4 text-sm text-muted-foreground">
            Your score is the average of your three answers, times ten. Only you
            can see it.
          </p>
        </section>
      </Card>
      <div className="flex flex-col gap-2 sm:flex-row">
        <Link href="/checkin" className={buttonVariants()}>
          Start a new check-in
        </Link>
        <Link
          href="/checkins"
          className={buttonVariants({ variant: "outline" })}
        >
          View past check-ins
        </Link>
      </div>
    </>
  )
}
