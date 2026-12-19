import createClient from "openapi-fetch"

import type { paths } from "./schema"

// Same origin: the Next.js rewrite forwards /api to FastAPI, so the session
// cookie stays first-party.
export const api = createClient<paths>({ baseUrl: "" })
