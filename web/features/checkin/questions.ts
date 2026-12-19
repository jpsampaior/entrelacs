import type { DraftAnswers } from "@/lib/api/types"

export type AnswerKey = keyof DraftAnswers

export const QUESTIONS: { key: AnswerKey; numeral: string; text: string }[] = [
  {
    key: "connected",
    numeral: "I",
    text: "How connected do you feel to the people around you?",
  },
  {
    key: "supported",
    numeral: "II",
    text: "How supported do you feel at work?",
  },
  {
    key: "workload",
    numeral: "III",
    text: "How manageable does your workload feel?",
  },
]
