# Ажил 2 — Код → нэгжийн тест (зөрүү илрүүлэлт)

- **AI:** Claude (Anthropic), загвар `claude-opus-5-5`, Claude Code орчин
- **Огноо:** 2026-12-14

## Prompt A — спецификаци + код (бүтэн файл)

```
Доорх validators.py файлыг БҮТНЭЭР нь өгч байна. Модулийн docstring нь
СПЕЦИФИКАЦИ, функцүүд нь хэрэгжүүлэлт. pytest тестүүд бич:
- спецификацийн дүрэм бүрд дор хаяж нэг эерэг, нэг сөрөг тест;
- зааг утгууд (урт 7/8, хоосон мөр, олон '@' г.м.);
- КОД СПЕЦИФИКАЦИАС ЗӨРВӨЛ тестийг СПЕЦИФИКАЦИЙН дагуу бич (кодыг дагах хэрэггүй).
Тест бүрд аль дүрмийг шалгаж буйг тайлбарт бич. Зөвхөн pytest, гаднын сан бүү хэрэглэ.

"""
Лаб 14, Ажил 2-ын бай модуль.

СПЕЦИФИКАЦИ (бизнесийн шаардлага):
  is_valid_email(email):
    1. '@' тэмдэгт яг НЭГ байх ёстой.
    2. '@'-ийн ДАРААХ хэсэгт дор хаяж нэг '.' байх ёстой (домэйн: b.co г.м).
    3. '@'-ийн өмнөх хэсэг хоосон биш байх ёстой.
    4. test.com домэйныг (дотоод тестийн домэйн тул) хүлээж авахгүй.
    Бүгд биелвэл True, эс бөгөөс False.

  password_strength(pw):
    'weak'   — урт < 8
    'medium' — урт >= 8, гэхдээ тоо ЭСВЭЛ үсэг дутуу
    'strong' — урт >= 8, дор хаяж нэг тоо БА нэг үсэгтэй

АНХААР: Хэрэгжүүлэлт спецификациас зөрсөн байж болно —
AI-гаар тест бичүүлээд аль нь буруугаа олох нь таны ажил.
"""


def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
```

### AI-ийн хариултын гол хэсэг

- 24 тест (параметрчилсэн кейсийг тусад нь тоолсноор) — `tests_ai/test_validators.py`.
  Засахаас өмнөх ТҮҮХИЙ хувилбар нь Ажил 2a-д commit хийгдсэн.
- AI-ийн тэмдэглэл: "Код дүрэм 1 (яг нэг '@'), 2 ('.' домэйнд), 3 (локал хэсэг хоосон биш)-ийг
  шалгадаггүй; `endswith('@test.com')` том үсгийг ялгадаг. `a@.com` нь домэйн '.'-ээр эхэлж
  байгаа тул хүчингүй гэж үзлээ."
- AI нууц үгийн функцэд зөрүү олоогүй.

## Prompt B — ЗӨВХӨН код (docstring-гүй)

```
Доорх Python функцүүдэд pytest тестүүд бич. Зааг утгуудыг хамруул.

def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
```

### AI-ийн хариултын гол хэсэг

- 13 тест — `tests_ai_code_only/test_validators_code_only.py`.
- AI кодын үйлдлийг "зөв" гэж үзсэн: `"@"` → True, `"a@b@example.com"` → True,
  `"user@localhost"` → True, `"A@TEST.COM"` → True гэх мэт. Алдаа гэж нэг ч зүйл хэлээгүй.


## Давтан ажиллуулсан дараалал

Ноорогт товчилсон хоёр оролтыг Starter-ийн файлаас бүтнээр нь оруулав.
2026-12-17-нд Codex (GPT-6) эхлээд B багцыг анхны код дээр ажиллуулсан.
Дараа нь A багцын хүлээлтийг өөрчлөлгүй туршсан.
