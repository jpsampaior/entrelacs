import { RoleGuard } from "@/features/auth/role-guard"

export default function EmployeeLayout({ children }: LayoutProps<"/">) {
  return <RoleGuard role="employee">{children}</RoleGuard>
}
