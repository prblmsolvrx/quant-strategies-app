import { test, expect } from '@playwright/test'

test.describe('Dashboard', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/')
  })

  test('should display home page', async ({ page }) => {
    await expect(page.locator('text=Ultimate Algorithmic Trading Platform')).toBeVisible()
  })

  test('should navigate to strategies', async ({ page }) => {
    await page.click('text=Strategies')
    await expect(page).toHaveURL(/.*strategies/)
  })

  test('should display stats cards', async ({ page }) => {
    await expect(page.locator('text=Total Strategies')).toBeVisible()
    await expect(page.locator('text=Portfolio Value')).toBeVisible()
    await expect(page.locator('text=Sharpe Ratio')).toBeVisible()
  })

  test('should navigate to analytics', async ({ page }) => {
    await page.click('text=Analytics')
    await expect(page).toHaveURL(/.*analytics/)
  })

  test('should display featured strategies', async ({ page }) => {
    await expect(page.locator('text=Featured Strategies')).toBeVisible()
  })
})

test.describe('Strategies Page', () => {
  test('should display strategy list', async ({ page }) => {
    await page.goto('/strategies')
    await expect(page.locator('text=All Strategies')).toBeVisible()
  })

  test('should filter strategies by category', async ({ page }) => {
    await page.goto('/strategies')
    await page.click('button:has-text("momentum")')
    // Add more assertions
  })
})

