import { test, expect } from "@playwright/test"

const EMAIL = `e2e-${Date.now()}@resq.local`
const PASSWORD = "resq-e2e-password-123456"

test("register a new citizen and log in", async ({ page }) => {
  await page.goto("/register")
  await page.getByRole("textbox", { name: "Email" }).fill(EMAIL)
  await page.getByRole("textbox", { name: "Password" }).fill(PASSWORD)
  await page.getByRole("textbox", { name: "Full name" }).fill("E2e Tester")
  await page.selectOption("select", "CITIZEN")
  await page.click('button:has-text("Create account")')
  await expect(page).toHaveURL("/")
  await page.goto("/citizen")
  await expect(page.getByText(/Welcome back/)).toBeVisible()
})

test("login and role-based access", async ({ page }) => {
  await page.goto("/login")
  await page.getByRole("textbox", { name: "Email" }).fill(EMAIL)
  await page.getByRole("textbox", { name: "Password" }).fill(PASSWORD)
  await page.click('button:has-text("Sign in")')
  await expect(page).toHaveURL("/")
  await page.goto("/command")
  await expect(page.getByText(/Not authorized/)).toBeVisible()
})

test("citizen can report an incident", async ({ page }) => {
  await page.goto("/login")
  await page.getByRole("textbox", { name: "Email" }).fill(EMAIL)
  await page.getByRole("textbox", { name: "Password" }).fill(PASSWORD)
  await page.click('button:has-text("Sign in")')
  await expect(page).toHaveURL("/")
  await page.goto("/citizen")

  await page.click('a:has-text("Report a new incident"), button:has-text("Report a new incident")')
  await expect(page).toHaveURL("/citizen/report")

  await page.click('text=Flood')
  await page.click('button:has-text("Next")')

  await page.fill("textarea", "Waterlogging after heavy rain; vehicles stranded.")
  await page.click('button:has-text("Next")')

  await page.getByRole("spinbutton", { name: "Latitude" }).fill("12.975")
  await page.getByRole("spinbutton", { name: "Longitude" }).fill("77.605")
  await page.getByRole("textbox", { name: "Address / location description" }).fill("MG Road, Bengaluru")
  await page.click('button:has-text("Next")')

  await page.click('text=High')
  await page.click('button:has-text("Next")')

  await page.click('button:has-text("Submit report")')
  await expect(page.getByText(/Incident reference/)).toBeVisible()
  await expect(
    page.getByText(/This does not mean a rescue team has been dispatched/)
  ).toBeVisible()
})
