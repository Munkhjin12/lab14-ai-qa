import { test, expect, type Locator, type Page } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

const demos = ['demo-v1.html', 'demo-v2.html'];
const selected = process.env.DEMO;
if (selected && !demos.includes(selected)) {
  throw new Error(`Танихгүй DEMO файл: ${selected}`);
}

const pageUrl = (name: string) => pathToFileURL(path.resolve(__dirname, '..', name)).href;

// Демо нь сервергүй. Товч дарснаар зөв маягтын submit үйл явдал үүсэхийг шалгана.
async function submitLogin(page: Page, button: Locator) {
  const form = page.locator('form');
  await expect(button).toHaveCount(1);
  await expect(button).toHaveAccessibleName('Нэвтрэх');
  await form.evaluate(element => {
    element.addEventListener('submit', event => {
      event.preventDefault();
      element.setAttribute('data-submitted', 'yes');
    }, { once: true });
  });
  await button.click();
  await expect(form).toHaveAttribute('data-submitted', 'yes');
}

for (const demo of selected ? [selected] : demos) {
  test.describe(demo, () => {
    test.beforeEach(async ({ page }) => {
      await page.goto(pageUrl(demo));
    });

    if (demo === 'demo-v1.html') {
      test('id локатор', async ({ page }) => {
        await submitLogin(page, page.locator('#loginBtn'));
      });
    } else {
      test('self-healing локатор', async ({ page }) => {
        await expect(page.locator('#loginBtn')).toHaveCount(0);
        await submitLogin(page, page.locator('form.auth-form button[type="submit"]'));
      });
    }

    test('семантик локатор', async ({ page }) => {
      await submitLogin(page, page.getByRole('button', { name: 'Нэвтрэх' }));
    });
  });
}
