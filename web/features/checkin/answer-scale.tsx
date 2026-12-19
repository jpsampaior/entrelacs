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
    <fieldset className="flex min-w-0 flex-1 flex-col">
      <legend
        id={legendId}
        className="mb-4 text-lg leading-snug font-bold tracking-tight text-heading sm:text-xl"
      >
        {question}
      </legend>
      <RadioGroup
        aria-labelledby={legendId}
        value={value}
        onValueChange={(next) => {
          if (typeof next === "number") onChange(next)
        }}
        className="flex w-full overflow-hidden rounded-lg border border-input bg-surface"
      >
        {VALUES.map((option) => (
          <Radio.Root
            key={option}
            value={option}
            data-filled={value !== null && option < value ? "" : undefined}
            className="flex h-11 min-w-6 flex-1 items-center justify-center border-l border-border text-sm font-medium text-heading tabular-nums transition-colors outline-none first:border-l-0 hover:bg-accent focus-visible:relative focus-visible:z-10 focus-visible:ring-3 focus-visible:ring-ring focus-visible:ring-inset data-filled:border-scale-fill-line data-filled:bg-scale-fill data-filled:hover:bg-brand-faint data-checked:border-primary data-checked:bg-primary data-checked:font-bold data-checked:text-primary-foreground data-checked:hover:bg-primary"
          >
            {option}
          </Radio.Root>
        ))}
      </RadioGroup>
      <div
        className="mt-2 flex justify-between text-sm text-muted-foreground"
        aria-hidden
      >
        <span>0 Not at all</span>
        <span>10 Completely</span>
      </div>
    </fieldset>
  )
}
