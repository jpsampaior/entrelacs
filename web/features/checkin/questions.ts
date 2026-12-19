import type { DraftAnswers } from "@/lib/api/types"

export type AnswerKey = keyof DraftAnswers

export const QUESTIONS: { key: AnswerKey; text: string }[] = [
  {
    key: "connected",
    text: "How connected do you feel to the people around you?",
  },
  { key: "supported", text: "How supported do you feel at work?" },
  { key: "workload", text: "How manageable does your workload feel?" },
]
