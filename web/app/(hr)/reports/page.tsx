import { Suspense } from "react"

import { PageSkeleton } from "@/components/page-skeleton"
import { ReportsScreen } from "@/features/reports/reports-screen"

export default function ReportsPage() {
  // useSearchParams (selected team) renders on the client under Suspense.
  return (
    <Suspense fallback={<PageSkeleton />}>
      <ReportsScreen />
    </Suspense>
  )
}
