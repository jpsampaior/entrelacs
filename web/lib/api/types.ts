import type { components } from "./schema"

type Schemas = components["schemas"]

export type LoginRequest = Schemas["LoginRequest"]
export type Me = Schemas["MeResponse"]
export type UserRole = Schemas["UserRole"]
