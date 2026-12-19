"use client"

import { Radio } from "@base-ui/react/radio"
import { RadioGroup } from "@base-ui/react/radio-group"

const VALUES = Array.from({ length: 11 }, (_, index) => index)

// Segmented 0–10 radio group: precise on touch and usable with arrow keys,
// which a slider is not.
export function AnswerScale({
  id,
  question,
  value,
  onChange,
}: {
  id: string
  question: string
  value: number | null
  onChange: (value: number) => void
}) {
  const legendId = `${id}-legend`

  return (
    <fieldset className="flex flex-col gap-3">
      <legend id={legendId} className="mb-3 text-base font-medium text-heading">
        {question}
      </legend>
      <RadioGroup
        aria-labelledby={legendId}
        value={value}
        onValueChange={(next) => {
          if (typeof next === "number") onChange(next)
        }}
        className="flex w-full"
      >
        {VALUES.map((option) => (
          <Radio.Root
            key={option}
            value={option}
            className="flex h-11 min-w-6 flex-1 items-center justify-center border border-r-0 border-input bg-card text-sm font-medium tabular-nums transition-colors outline-none first:rounded-l-lg last:rounded-r-lg last:border-r hover:bg-accent focus-visible:relative focus-visible:z-10 focus-visible:ring-3 focus-visible:ring-ring/50 data-checked:border-primary data-checked:bg-primary data-checked:text-primary-foreground"
          >
            {option}
          </Radio.Root>
        ))}
      </RadioGroup>
      <div
        className="flex justify-between text-sm text-muted-foreground"
        aria-hidden
      >
        <span>0 — Not at all</span>
        <span>10 — Completely</span>
      </div>
    </fieldset>
  )
}
