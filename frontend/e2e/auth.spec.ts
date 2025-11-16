import { test, expect } from '@playwright/test'

test.describe('Authentication Flow', () => {
  test('should allow user to register', async ({ page }) => {
    await page.goto('/register')

    // Fill registration form
    await page.fill('input[name="email"]', 'testuser@example.com')
    await page.fill('input[name="username"]', 'testuser')
    await page.fill('input[name="password"]', 'TestPassword123!')
    await page.fill('input[name="confirmPassword"]', 'TestPassword123!')

    // Submit form
    await page.click('button[type="submit"]')

    // Should redirect to dashboard after successful registration
    await expect(page).toHaveURL(/\/dashboard/, { timeout: 5000 })
  })

  test('should show validation errors for invalid registration', async ({ page }) => {
    await page.goto('/register')

    // Fill with mismatched passwords
    await page.fill('input[name="email"]', 'test@example.com')
    await page.fill('input[name="username"]', 'test')
    await page.fill('input[name="password"]', 'password123')
    await page.fill('input[name="confirmPassword"]', 'different')

    // Submit form
    await page.click('button[type="submit"]')

    // Should show error toast
    await expect(page.locator('text=Passwords do not match')).toBeVisible({ timeout: 3000 })
  })

  test('should allow user to login', async ({ page }) => {
    await page.goto('/login')

    // Fill login form
    await page.fill('input[name="email"]', 'testuser@example.com')
    await page.fill('input[name="password"]', 'TestPassword123!')

    // Submit form
    await page.click('button[type="submit"]')

    // Should redirect to dashboard after successful login
    await expect(page).toHaveURL(/\/dashboard/, { timeout: 5000 })
  })

  test('should show error for invalid credentials', async ({ page }) => {
    await page.goto('/login')

    // Fill with wrong credentials
    await page.fill('input[name="email"]', 'wrong@example.com')
    await page.fill('input[name="password"]', 'WrongPassword!')

    // Submit form
    await page.click('button[type="submit"]')

    // Should show error toast
    await expect(page.locator('text=/Login Failed|Failed to login/i')).toBeVisible({ timeout: 3000 })
  })

  test('should allow user to logout', async ({ page, context }) => {
    // First login
    await page.goto('/login')
    await page.fill('input[name="email"]', 'testuser@example.com')
    await page.fill('input[name="password"]', 'TestPassword123!')
    await page.click('button[type="submit"]')

    // Wait for dashboard
    await expect(page).toHaveURL(/\/dashboard/, { timeout: 5000 })

    // Click logout button
    await page.click('button:has-text("ログアウト"), button:has-text("Logout")')

    // Should redirect to login page
    await expect(page).toHaveURL(/\/login/, { timeout: 5000 })
  })
})
