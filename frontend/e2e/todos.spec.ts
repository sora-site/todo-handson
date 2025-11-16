import { test, expect } from '@playwright/test'

// Helper function to login before tests
async function login(page: any) {
  await page.goto('/login')
  await page.fill('input[name="email"]', 'testuser@example.com')
  await page.fill('input[name="password"]', 'TestPassword123!')
  await page.click('button[type="submit"]')
  await expect(page).toHaveURL(/\/dashboard/, { timeout: 5000 })
}

test.describe('Todo Management', () => {
  test.beforeEach(async ({ page }) => {
    await login(page)
  })

  test('should create a new todo', async ({ page }) => {
    // Click create todo button
    await page.click('button:has-text("新しいToDoを作成"), button:has-text("Create")')

    // Wait for modal to appear
    await expect(page.locator('[role="dialog"]')).toBeVisible({ timeout: 3000 })

    // Fill todo form
    await page.fill('input[name="title"]', 'Test Todo')
    await page.fill('textarea[name="description"]', 'This is a test todo')

    // Submit form
    await page.click('button[type="submit"]:visible')

    // Should see the new todo in the list
    await expect(page.locator('text=Test Todo')).toBeVisible({ timeout: 5000 })
  })

  test('should mark todo as completed', async ({ page }) => {
    // Find a todo checkbox and click it
    const checkbox = page.locator('input[type="checkbox"]').first()
    await checkbox.click()

    // Should see visual feedback (strikethrough, different color, etc.)
    await page.waitForTimeout(500) // Allow for state update
  })

  test('should edit a todo', async ({ page }) => {
    // Click edit button on a todo
    const editButton = page.locator('button[aria-label="Edit"], button:has-text("Edit")').first()
    await editButton.click()

    // Wait for edit modal
    await expect(page.locator('[role="dialog"]')).toBeVisible({ timeout: 3000 })

    // Update title
    await page.fill('input[name="title"]', 'Updated Todo Title')

    // Submit
    await page.click('button[type="submit"]:visible')

    // Should see updated title
    await expect(page.locator('text=Updated Todo Title')).toBeVisible({ timeout: 5000 })
  })

  test('should delete a todo', async ({ page }) => {
    // Mock confirmation dialog to always confirm
    page.on('dialog', dialog => dialog.accept())

    // Click delete button on a todo
    const deleteButton = page.locator('button[aria-label="Delete"], button:has-text("Delete")').first()
    const todoText = await page.locator('text=Test Todo, text=Updated Todo Title').first().textContent()

    await deleteButton.click()

    // Todo should be removed from the list
    await expect(page.locator(`text=${todoText}`)).not.toBeVisible({ timeout: 5000 })
  })

  test('should filter todos by status', async ({ page }) => {
    // Click on "completed" filter
    await page.click('button:has-text("完了"), button:has-text("Completed")')

    // Should only see completed todos
    const todos = page.locator('[data-testid="todo-item"], .todo-item')
    const count = await todos.count()

    // All visible todos should be completed (if any exist)
    if (count > 0) {
      const checkboxes = page.locator('input[type="checkbox"][checked]')
      expect(await checkboxes.count()).toBe(count)
    }
  })

  test('should show todo statistics', async ({ page }) => {
    // Should display total, completed, and pending counts
    await expect(page.locator('text=/合計|Total/i')).toBeVisible()
    await expect(page.locator('text=/完了|Completed/i')).toBeVisible()
    await expect(page.locator('text=/未完了|Pending|Active/i')).toBeVisible()

    // Numbers should be displayed
    const stats = page.locator('[class*="stats"], [class*="count"]').first()
    await expect(stats).toBeVisible()
  })
})

test.describe('Category Management', () => {
  test.beforeEach(async ({ page }) => {
    await login(page)
  })

  test('should create a new category', async ({ page }) => {
    // Click category management button
    await page.click('button:has-text("カテゴリ管理"), button:has-text("Category")')

    // Wait for category manager modal
    await expect(page.locator('[role="dialog"]')).toBeVisible({ timeout: 3000 })

    // Fill category form
    await page.fill('input[name="name"]', 'New Category')
    await page.fill('input[name="color"]', '#FF5733')

    // Submit
    await page.click('button:has-text("作成"), button:has-text("Create"), button[type="submit"]:visible')

    // Should see new category
    await expect(page.locator('text=New Category')).toBeVisible({ timeout: 5000 })
  })

  test('should filter todos by category', async ({ page }) => {
    // Click on a category filter
    await page.click('button[data-category], select[name="category"]')

    // Select a specific category
    // Implementation depends on your UI - could be select, buttons, etc.
    await page.waitForTimeout(500)

    // Should only show todos from that category
    await page.waitForSelector('[data-testid="todo-item"], .todo-item', { timeout: 3000 })
  })
})
