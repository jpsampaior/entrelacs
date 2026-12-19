import { CheckinResult } from "@/features/checkin/checkin-result"

export default async function CheckinResultPage({
  params,
}: PageProps<"/checkins/[id]">) {
  const { id } = await params
  return <CheckinResult id={id} />
}
