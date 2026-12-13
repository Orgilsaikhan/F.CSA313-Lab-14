# Ажил 3 — Self-healing локатор (AI-ийн түүхий гаралт)

| | |
|---|---|
| AI туслах | Claude (Anthropic) — **AI 2** |
| Загвар / хувилбар | Claude Haiku 5.5 (`claude-haiku-5-5`) |
| Огноо | 2026-12-13 |
| Нөхцөл | Шинэ, контекстгүй сесс; хэрэгсэлгүй — хуудсыг нээж, тестийг ажиллуулж чадахгүй |

AI-д өгсөн: эвдэрсэн тестийн мөр + `demo-v2.html`-ийн **бүтэн DOM** (Starter-ийн файл, өөрчлөлтгүй). `demo-v1.html`-ийг өгөөгүй — self-healing хэрэгсэл шиг зөвхөн шинэ DOM-оос сэргээх нөхцөл.

## Prompt (2026-12-13)

````text
Playwright тест маань нэвтрэх хуудасны шинэ хувилбар дээр унасан. Хуучин тест:

```ts
await page.locator('#loginBtn').click();
```

Шинэчилсэн хуудасны (demo-v2.html) DOM:

```html
<!DOCTYPE html>
<html lang="mn">
<head><meta charset="utf-8"><title>Нэвтрэх — v2 (шинэчилсэн дизайн)</title></head>
<body>
  <header><h1>Тавтай морил</h1></header>
  <main>
    <form class="auth-form">
      <div class="field"><input name="user_email" type="email" placeholder="И-мэйл хаяг"></div>
      <div class="field"><input name="user_password" type="password" placeholder="Нууц үг"></div>
      <button class="btn btn-primary" type="submit">Нэвтрэх</button>
    </form>
  </main>
</body>
</html>
```

Эвдэрсэн #loginBtn локаторын оронд шинэ локатор санал болго, итгэлцлийн үндэслэлээ тайлбарла.
````

## AI-ийн хариулт — түүхий (засваргүй)

Хуучин `#loginBtn` локатор v2 хуудсанд байхгүй болсон тул Playwright элемент олж чадахгүй, timeout-д орж тест унана.

Шинэ локатор:

```ts
await page.getByRole('button', { name: 'Нэвтрэх' }).click();
```

Хэрэв формын дотор л хайх нь илүү тодорхой байвал:

```ts
await page.locator('form.auth-form').getByRole('button', { name: 'Нэвтрэх' }).click();
```

Итгэлцлийн үндэслэл:

1. Role + харагдах нэр. Товч нь `<button>` элемент бөгөөд текст нь "Нэвтрэх". Playwright-ийн зөвлөсөн арга бөгөөд хэрэглэгч харж буй зүйлтэй ойр тул дизайн, class, id өөрчлөгдөхөд ихэвчлэн эвдрэхгүй.
2. `#loginBtn` шиг id-д суурилсан локатор яг одоо болсон шиг устаж болно. `.btn-primary` шиг class-д суурилсан локатор дизайн шинэчлэлтээр солигдож болно. Хоёулаа найдваргүй.
3. Одоогийн DOM-д таарах элемент ганц тул strict mode алдаа гарахгүй. Хуудсанд өөр "Нэвтрэх" товч нэмэгдвэл `form.auth-form`-оор хязгаарлах эсвэл `{ name: 'Нэвтрэх', exact: true }` ашиглана.
4. Сул хувилбарууд: `page.locator('button[type="submit"]')` ажиллана ч зөвхөн нэг формтой хуудсанд найдвартай. `nth()`, XPath, `div > div > button` гэх мэт DOM-ийн байрлалд суурилсан локатор layout өөрчлөгдөхөд хамгийн түрүүнд эвддэг тул ашиглахгүй.

Оролтын талбарууд дээр мөн ижил арга хэрэглэж болно:

```ts
await page.getByPlaceholder('И-мэйл хаяг').fill('test@example.com');
await page.getByPlaceholder('Нууц үг').fill('secret');
```

Placeholder нь текст солигдоход эвдрэх боломжтой тул илүү найдвартай бол `page.locator('input[name="user_email"]')` ашиглаж болно.

---

## Миний шийдвэр

- AI-ийн **2 санал хоёулаа** `tests_pw/login.spec.ts`-д тусдаа «self-healing» тест болгон нэмсэн (санал 1 = `getByRole`, санал 2 = `form.auth-form` + `getByRole`), `demo-v2.html` дээр ажиллуулсан → `results/pw-v2-healed.txt`.
- Анхаарал: AI-ийн **үндсэн санал нь семантик локатор өөрөө** — өөрөөр хэлбэл «эмчилгээ» нь «урьдчилан сэргийлэлт» рүү шилжих зөвлөмж болсон. Санал 2 нь v2-ын `class="auth-form"`-д уягдсан тул v1 дээр ажиллахгүй — `results/pw-healed-on-v1.txt` (README «Ажил 3»).
- AI-ийн 4-р зүйлд дурдсан `button[type="submit"]`-ийг тест болгоогүй (AI өөрөө «сул» гэж үнэлсэн).
