import { expect, test, type Page } from "@playwright/test"

// Seeded employees with no check-ins (Finance, Globex). Each project uses its
// own account so desktop and mobile runs never share a draft.
const ACCOUNTS: Record<string, string> = {
  desktop: "fabio.ferraz@globex.test",
  mobile: "greta.gomez@globex.test",
}
const PASSWORD = process.env.DEMO_PASSWORD ?? "demo-local-only"

const CONNECTED = "How connected do you feel to the people around you?"
const SUPPORTED = "How supported do you feel at work?"
const WORKLOAD = "How manageable does your workload feel?"

function answer(page: Page, question: string, value: number) {
  return page
    .getByRole("radiogroup", { name: question })
    .getByRole("radio", { name: String(value), exact: true })
}

test("employee saves a draft, resumes it and submits", async ({
  page,
}, testInfo) => {
  const email = ACCOUNTS[testInfo.project.name]
  if (!email) throw new Error(`No account for ${testInfo.project.name}`)

  await page.goto("/")
  await expect(page).toHaveURL(/\/login$/)
  await page.getByLabel("Email").fill(email)
  await page.getByLabel("Password").fill(PASSWORD)
  await page.getByRole("button", { name: "Sign in" }).click()
  await expect(page).toHaveURL(/\/checkin$/)

  // Partial answer autosaves.
  await answer(page, CONNECTED, 7).click()
  await expect(page.getByText(/^Autosaved at \d\d:\d\d$/)).toBeVisible()
  await expect(page.getByRole("button", { name: "Submit" })).toBeDisabled()

  // A reload resumes the draft.
  await page.reload()
  await expect(answer(page, CONNECTED, 7)).toBeChecked()
  await expect(page.getByText("Draft", { exact: true })).toBeVisible()

  // Keyboard: arrow keys move within the scale.
  await answer(page, SUPPORTED, 7).click()
  await page.keyboard.press("ArrowRight")
  await expect(answer(page, SUPPORTED, 8)).toBeChecked()
  await answer(page, WORKLOAD, 8).click()
  await expect(page.getByText(/^Autosaved at/)).toBeVisible()

  await page.getByRole("button", { name: "Submit" }).click()

  await expect(page).toHaveURL(/\/checkins\/[0-9a-f-]{36}$/)
  await expect(
    page.getByRole("heading", { name: "Check-in result" })
  ).toBeVisible()
  await expect(page.getByText("76.7", { exact: true })).toBeVisible()

  // The submitted check-in is in the history; the form starts empty again.
  await page.getByRole("link", { name: "View past check-ins" }).click()
  await expect(page.getByText("Score 76.7 / 100").first()).toBeVisible()
  await page.getByRole("link", { name: "Go to check-in" }).click()
  await expect(answer(page, CONNECTED, 7)).not.toBeChecked()
})
