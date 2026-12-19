import { cn } from "@/lib/utils"

const tones = {
  brand: "text-brand",
  inverse: "text-primary-foreground",
}

export function Wordmark({ tone }: { tone: keyof typeof tones }) {
  return (
    <span className={cn("text-xl font-bold tracking-tight", tones[tone])}>
      entrelacs
    </span>
  )
}
