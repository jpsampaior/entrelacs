import { RoleGuard } from "@/features/auth/role-guard"

export default function HrLayout({ children }: LayoutProps<"/">) {
  return <RoleGuard role="hr">{children}</RoleGuard>
}
