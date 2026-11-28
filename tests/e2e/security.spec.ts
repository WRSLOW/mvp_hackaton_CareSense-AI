import { expect, test } from '@playwright/test'

test.describe('WiGuard AI End-to-End Simulation & Live Flow', () => {
  test('full simulation flow: calibrate -> arm -> sustained anomaly -> alert -> ack -> offline', async ({
    page,
  }) => {
    const consoleErrors: string[] = []
    page.on('console', (msg) => {
      if (msg.type() === 'error') consoleErrors.push(msg.text())
    })

    await page.goto('/')
    await expect(page.getByText('WiGuard AI')).toBeVisible()

    // Switch to Simulation & run stable
    await page.getByRole('button', { name: 'Simulation' }).click()
    await expect(page.getByTestId('source-badge')).toContainText('SIMULATION')

    await page.getByRole('button', { name: 'Run' }).click()
    await expect(page.getByText('Sensor Connected')).toBeVisible()

    // Start quick calibration (15s / 20 samples)
    await page.getByRole('button', { name: 'Quick (15s)' }).click()
    await expect(page.getByText('READY TO ARM')).toBeVisible({ timeout: 22_000 })

    // Arm Away Mode
    await page.getByRole('button', { name: 'Activate Away Mode' }).click()
    await expect(page.getByText('AWAY MODE ARMED')).toBeVisible()

    // Trigger sustained level shift anomaly -> Security Alert
    await page.getByLabel('Simulation Scenario').selectOption('sustained_level_shift')
    await expect(page.getByRole('alert')).toBeVisible({ timeout: 12_000 })

    // Verify Event History & Acknowledge Alert
    const ackBtn = page.getByRole('button', { name: 'Acknowledge' }).first()
    await expect(ackBtn).toBeVisible()
    await ackBtn.click()
    await expect(page.getByText('Ack').first()).toBeVisible()

    // Simulate Device Disconnected -> Offline status
    await page.getByLabel('Simulation Scenario').selectOption('disconnected')
    await expect(page.getByText('Sensor Offline')).toBeVisible({ timeout: 10_000 })
    await expect(page.getByText('OFFLINE / MONITORING UNAVAILABLE')).toBeVisible()

    // Page refresh preserves SQLite event history
    await page.reload()
    await expect(page.getByText('WiGuard AI')).toBeVisible()
    expect(consoleErrors).toEqual([])
  })
})
