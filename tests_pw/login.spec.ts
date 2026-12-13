import { test, expect } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

// demo файлыг file:// URL болгоно (зам дахь зай, кирилл үсгийг зөв кодлоно)
const pageUrl = (name: string) => pathToFileURL(path.resolve(__dirname, '..', name)).href;

// Аль хуудсыг шалгахаа орчны хувьсагчаар сольно:
//   DEMO=demo-v2.html npx playwright test
const DEMO = process.env.DEMO ?? 'demo-v1.html';

test(`id локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('#loginBtn').click();
});

// Ажил 3: AI-ийн санал болгосон (self-healing) локаторууд — prompts/ajil3.md.
// Эдгээр нь v2-ын DOM-оос сэргээсэн засвар тул анхдагчаар demo-v2.html дээр ажиллана.
// Сэргээсэн локатор хуучин хуудсанд ажиллах эсэхийг шалгах туршилт:
//   HEALED_DEMO=demo-v1.html npx playwright test -g self-healing
const HEALED_DEMO = process.env.HEALED_DEMO ?? 'demo-v2.html';

test(`self-healing (AI санал 1: getByRole) — ${HEALED_DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(HEALED_DEMO));
  await page.getByRole('button', { name: 'Нэвтрэх' }).click();
});

test(`self-healing (AI санал 2: form.auth-form > getByRole) — ${HEALED_DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(HEALED_DEMO));
  await page.locator('form.auth-form').getByRole('button', { name: 'Нэвтрэх' }).click();
});

// Ажил 3: семантик локатор — хэрэглэгчийн харж буй үүрэг + нэр. v1, v2 хоёуланд:
//   npx playwright test -g семантик                      (v1)
//   DEMO=demo-v2.html npx playwright test -g семантик    (v2)
test(`семантик локатор getByRole — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  const button = page.getByRole('button', { name: 'Нэвтрэх' });
  await expect(button).toHaveCount(1);
  await button.click();
});
