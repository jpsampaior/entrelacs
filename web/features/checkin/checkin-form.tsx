"use client"

import { CircleAlert, Loader2 } from "lucide-react"
import Link from "next/link"
import { useRouter } from "next/navigation"
import { useForm, useWatch } from "react-hook-form"
import { toast } from "sonner"
import { z } from "zod"

import { RequestError } from "@/components/request-error"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { Skeleton } from "@/components/ui/skeleton"
import { errorMessage } from "@/lib/api/errors"
import type { Draft, DraftAnswers } from "@/lib/api/types"
import { formatTime } from "@/lib/format"
import { cn } from "@/lib/utils"

import { AnswerScale } from "./answer-scale"
import { QUESTIONS, type AnswerKey } from "./questions"
import { useDraft, useSaveDraft, useSubmitDraft } from "./use-checkins"

const answer = z.number().int().min(0).max(10)
// Mirrors the API's submit rule; the server stays the authority.
const completeSchema = z.object({
  connected: answer,
  supported: answer,
  workload: answer,
})

export function CheckinForm() {
  const draft = useDraft()

  return (
    <>
      <div className="flex flex-col gap-2">
        <div className="flex items-center gap-3">
          <h1 className="text-2xl font-bold tracking-tight text-heading">
            Check-in
          </h1>
          {draft.data && <Badge variant="secondary">Draft</Badge>}
        </div>
        <p className="text-sm text-muted-foreground">
          Answer each question from 0 to 10. Your answers save as you go.{" "}
          <Link href="/checkins" className="text-primary underline">
            View past check-ins
          </Link>
        </p>
      </div>
      {draft.isPending && (
        <div className="flex flex-col gap-6" aria-busy="true">
          {QUESTIONS.map((question) => (
            <Skeleton key={question.key} className="h-36 w-full" />
          ))}
        </div>
      )}
      {draft.isError && (
        <RequestError
          title="Couldn't load your check-in"
          message={errorMessage(draft.error)}
          onRetry={() => void draft.refetch()}
        />
      )}
      {draft.isSuccess && <CheckinEditor initial={draft.data} />}
    </>
  )
}

function CheckinEditor({ initial }: { initial: Draft | null }) {
  const router = useRouter()
  const save = useSaveDraft()
  const submit = useSubmitDraft()
  const { control, getValues, setValue } = useForm<DraftAnswers>({
    defaultValues: {
      connected: initial?.connected ?? null,
      supported: initial?.supported ?? null,
      workload: initial?.workload ?? null,
    },
  })
  const values = useWatch({ control })
  const complete = completeSchema.safeParse(values).success
  const canSubmit = complete && !save.isPending && !save.isError

  const saveNow = (source: "auto" | "manual") =>
    save.mutate({ answers: getValues(), source })

  const onAnswer = (key: AnswerKey, value: number) => {
    setValue(key, value)
    saveNow("auto")
  }

  const onSubmit = () =>
    submit.mutate(undefined, {
      onSuccess: (checkin) => {
        toast.success("Check-in submitted")
        router.push(`/checkins/${checkin.id}`)
      },
    })

  return (
    <>
      {QUESTIONS.map((question) => (
        <Card key={question.key}>
          <CardContent>
            <AnswerScale
              id={question.key}
              question={question.text}
              value={values[question.key] ?? null}
              onChange={(value) => onAnswer(question.key, value)}
            />
          </CardContent>
        </Card>
      ))}

      {submit.isError && (
        <Alert variant="destructive" role="alert">
          <CircleAlert aria-hidden />
          <AlertDescription>
            Couldn&apos;t submit your check-in. {errorMessage(submit.error)}
          </AlertDescription>
        </Alert>
      )}

      <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
        <SaveStatus save={save} initial={initial} />
        <Button
          className="w-full sm:order-3 sm:ml-auto sm:w-auto"
          disabled={!canSubmit || submit.isPending}
          aria-busy={submit.isPending}
          aria-describedby={complete ? undefined : "submit-hint"}
          onClick={onSubmit}
        >
          {submit.isPending && <Loader2 className="animate-spin" aria-hidden />}
          Submit
        </Button>
        <Button
          variant="secondary"
          className="w-full sm:order-1 sm:w-auto"
          disabled={save.isPending}
          aria-busy={save.isPending && save.variables.source === "manual"}
          onClick={() => saveNow("manual")}
        >
          {save.isPending && save.variables.source === "manual" && (
            <Loader2 className="animate-spin" aria-hidden />
          )}
          Save draft
        </Button>
      </div>
      {!complete && (
        <p id="submit-hint" className="text-sm text-muted-foreground">
          Answer all three questions to submit.
        </p>
      )}
    </>
  )
}

function SaveStatus({
  save,
  initial,
}: {
  save: ReturnType<typeof useSaveDraft>
  initial: Draft | null
}) {
  let text = ""
  if (save.isPending) text = "Saving…"
  else if (save.isSuccess) {
    const verb = save.variables.source === "manual" ? "Saved" : "Autosaved"
    text = `${verb} at ${formatTime(new Date(save.data.updatedAt))}`
  } else if (initial) {
    text = `Saved at ${formatTime(new Date(initial.updatedAt))}`
  }

  return (
    <p
      aria-live="polite"
      className={cn(
        "flex items-center gap-2 text-sm sm:order-2",
        save.isError ? "text-destructive" : "text-muted-foreground"
      )}
    >
      {save.isError ? (
        <>
          <CircleAlert className="size-4" aria-hidden />
          Couldn&apos;t save your answers. Use Save draft to try again.
        </>
      ) : (
        text
      )}
    </p>
  )
}
