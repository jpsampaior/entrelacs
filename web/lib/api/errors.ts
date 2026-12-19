const FALLBACK_MESSAGE =
  "Something went wrong. Check your connection and try again."

export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly code: string,
    message: string
  ) {
    super(message)
    this.name = "ApiError"
  }
}

function isEnvelope(body: unknown): body is { code: string; message: string } {
  return (
    typeof body === "object" &&
    body !== null &&
    "code" in body &&
    "message" in body &&
    typeof body.code === "string" &&
    typeof body.message === "string"
  )
}

// The API answers every error with { code, message }; anything else (proxy
// errors, network failures) becomes a generic message.
export function toApiError(response: Response, body: unknown): ApiError {
  if (isEnvelope(body)) {
    return new ApiError(response.status, body.code, body.message)
  }
  return new ApiError(response.status, "INTERNAL", FALLBACK_MESSAGE)
}

export function errorMessage(error: unknown): string {
  return error instanceof ApiError ? error.message : FALLBACK_MESSAGE
}
