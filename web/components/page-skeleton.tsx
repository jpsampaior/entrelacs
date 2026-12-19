import { Skeleton } from "@/components/ui/skeleton"

export function PageSkeleton() {
  return (
    <div aria-busy="true" aria-label="Loading">
      <div className="min-h-16 bg-primary" />
      <div className="mx-auto flex w-full max-w-3xl flex-col gap-6 px-4 py-8 sm:px-6">
        <Skeleton className="h-9 w-48" />
        <Skeleton className="h-40 w-full" />
      </div>
    </div>
  )
}
