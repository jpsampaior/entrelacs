import type { components } from "./schema"

type Schemas = components["schemas"]

export type LoginRequest = Schemas["LoginRequest"]
export type Me = Schemas["MeResponse"]
export type UserRole = Schemas["UserRole"]
export type DraftAnswers = Schemas["DraftAnswers"]
export type Draft = Schemas["DraftResponse"]
export type CheckinSummary = Schemas["CheckinSummary"]
export type CheckinDetail = Schemas["CheckinDetail"]
export type TeamOption = Schemas["TeamOption"]
export type ReportSummary = Schemas["ReportSummary"]
