import { Skeleton } from "@/components/ui/skeleton"

export function LoadingState() {
  return (
    <div className="container py-8 space-y-6">
      <div className="text-center mb-8">
        <h2 className="text-2xl font-semibold">Analyzing your document...</h2>
      </div>

      <div className="space-y-4 max-w-4xl mx-auto">
        {[1, 2, 3].map((i) => (
          <div
            key={i}
            className="rounded-lg border bg-card p-6 space-y-3"
          >
            <Skeleton className="h-6 w-3/4" />
            <Skeleton className="h-4 w-full" />
            <Skeleton className="h-4 w-5/6" />
            <div className="flex gap-2 pt-2">
              <Skeleton className="h-6 w-20" />
              <Skeleton className="h-6 w-24" />
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
