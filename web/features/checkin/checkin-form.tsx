"use client"

import { Check, CircleAlert, Loader2 } from "lucide-react"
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
          <h1 className="text-3xl font-bold tracking-tight text-heading">
            Check-in
          </h1>
          {draft.data && <Badge variant="brand">Draft</Badge>}
        </div>
        <p className="text-muted-foreground">
          Answer each question from 0 to 10. Your answers save as you go.
        </p>
      </div>
      {draft.isPending && (
        <div className="flex flex-col gap-4" aria-busy="true">
          {QUESTIONS.map((question) => (
            <Skeleton key={question.key} className="h-40 w-full" />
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
  const answered = QUESTIONS.filter(
    (question) => typeof values[question.key] === "number"
  ).length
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
      <div className="-mt-2 flex flex-col gap-2 sm:max-w-48">
        <p className="text-sm text-muted-foreground" aria-live="polite">
          {answered} of {QUESTIONS.length} answered
        </p>
        <div className="grid grid-cols-3 gap-1" aria-hidden>
          {QUESTIONS.map((question, index) => (
            <span
              key={question.key}
              data-done={index < answered ? "" : undefined}
              className="h-1.5 rounded-full bg-input transition-colors data-done:bg-brand"
            />
          ))}
        </div>
      </div>
      <div className="flex flex-col gap-4">
        {QUESTIONS.map((question) => (
          <Card key={question.key}>
            <CardContent className="flex flex-col gap-1 sm:flex-row sm:gap-4">
              <span
                aria-hidden
                className="shrink-0 font-numeral text-3xl leading-none text-brand-faint italic sm:w-16 sm:text-center sm:text-5xl"
              >
                {question.numeral}
              </span>
              <AnswerScale
                id={question.key}
                question={question.text}
                value={values[question.key] ?? null}
                onChange={(value) => onAnswer(question.key, value)}
              />
            </CardContent>
          </Card>
        ))}
      </div>

      {submit.isError && (
        <Alert variant="destructive" role="alert">
          <CircleAlert aria-hidden />
          <AlertDescription>
            Couldn&apos;t submit your check-in. {errorMessage(submit.error)}
          </AlertDescription>
        </Alert>
      )}

      <div className="sticky bottom-0 z-10 -mt-2 flex flex-col gap-2 border-t bg-background py-3.5">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <SaveStatus save={save} initial={initial} />
          <div className="grid grid-cols-2 gap-2 sm:flex">
            <Button
              variant="outline"
              disabled={save.isPending}
              aria-busy={save.isPending && save.variables.source === "manual"}
              onClick={() => saveNow("manual")}
            >
              {save.isPending && save.variables.source === "manual" && (
                <Loader2 className="animate-spin" aria-hidden />
              )}
              Save draft
            </Button>
            <Button
              disabled={!canSubmit || submit.isPending}
              aria-busy={submit.isPending}
              aria-describedby={complete ? undefined : "submit-hint"}
              onClick={onSubmit}
            >
              {submit.isPending && (
                <Loader2 className="animate-spin" aria-hidden />
              )}
              Submit
            </Button>
          </div>
        </div>
        {!complete && (
          <p id="submit-hint" className="text-sm text-muted-foreground">
            Answer all three questions to submit.
          </p>
        )}
      </div>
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
        "flex items-center gap-2 text-sm",
        save.isError ? "text-destructive" : "text-muted-foreground"
      )}
    >
      {save.isError ? (
        <>
          <CircleAlert className="size-4" aria-hidden />
          Couldn&apos;t save your answers. Use Save draft to try again.
        </>
      ) : (
        text && (
          <>
            {save.isSuccess && (
              <Check className="size-4 text-success" aria-hidden />
            )}
            <span>{text}</span>
          </>
        )
      )}
    </p>
  )
}
