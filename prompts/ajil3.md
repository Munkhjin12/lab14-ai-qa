# Ажил 3 — Self-healing локатор

- **AI:** Claude (Anthropic), загвар `claude-opus-5-5`, Claude Code орчин
- **Огноо:** 2026-12-14

## Prompt

```
Playwright тест #loginBtn локатороор "Нэвтрэх" товчийг дардаг байсан. UI шинэчлэгдсэний
дараа тест TimeoutError: locator.click: Timeout 10000ms exceeded өгч байна.
Шинэ хуудасны DOM доор. Эвдэрсэн #loginBtn локаторын оронд шинэ локатор санал болго,
нэр дэвшигч бүрд итгэлцлийн оноо (0-1) өгч үндэслэлээ тайлбарла.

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

## AI-ийн хариулт (гол хэсэг)

| # | Локатор | Итгэлцэл | Үндэслэл |
|---|---|---|---|
| 1 | `form.auth-form button[type="submit"]` | 0.90 | Нэвтрэлтийн маягтын анги + submit төрөл; хуудсанд ийм товч ганц. Хуучин `#loginBtn` ч `type="submit"` байсан. |
| 2 | `button.btn-primary` | 0.70 | Ганц primary товч, гэхдээ CSS класс нь загварын шинэчлэлээр өөрчлөгдөх эрсдэлтэй. |
| 3 | `button:has-text("Нэвтрэх")` | 0.85 | Хуучин товчны текст хадгалагдсан; текст орчуулгаар өөрчлөгдвөл эвдэрнэ. |

AI-ийн зөвлөмж: #1-ийг хэрэглэх. Мөн "урт хугацаанд `getByRole('button', { name: 'Нэвтрэх' })`
эсвэл `data-testid` хэрэглэвэл ийм эвдрэл гарахгүй" гэж нэмсэн.

## Хэрэгжүүлэлт, шалгалт

Товчилсон DOM-ыг Starter-ийн demo-v2.html файлаас нөхөв.
2026-12-17-нд Codex (GPT-6) эхний саналыг v2 дээр туршив.
v1-д auth-form анги байхгүй тул тухайн хувилбарт анхны id-г ашиглав.
Хоёр хувилбарт семантик локаторыг ижил кодоор шалгана.
Товч ганц эсэх, хүртээмжийн нэр, маягтын submit үйл явдлыг тусад нь батална.
