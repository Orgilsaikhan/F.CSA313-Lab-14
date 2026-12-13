# Ажил 2 — Код → нэгжийн тест (AI-ийн гаралт)

| | |
|---|---|
| AI туслах | Claude (Anthropic) — **AI 1** |
| Загвар / хувилбар | Claude Sonnet 5.5 (`claude-sonnet-5-5`) |
| Огноо | 2026-12-13 |
| Нөхцөл | Prompt бүр **тусдаа шинэ, контекстгүй** сесс (A ба B бие биеэ хараагүй); хэрэгсэлгүй — кодыг ажиллуулж чадахгүй |

Харьцуулалтын туршилт тул хоёр prompt-д **ижил загвар** ашигласан: ялгаа нь зөвхөн оролт (спецификаци + код vs зөвхөн код).

---

## Prompt A — файл БҮТНЭЭРЭЭ (спецификаци + код) → `tests_ai/`

````text
Энэ Python модульд pytest тестүүд бич: зааг утгууд, алдааны замууд, parametrize ашигла. Спецификаци нь docstring-д бий. Код спецификациас зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бич — кодын одоогийн гаралтад бүү тааруул. Модулийг `import validators` гэж импортлоно; тест файл `tests_ai/test_validators.py` болно. Бүтэн тест файлыг нэг код блокоор өг.

```python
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
````

(Буулгасан файл = `git show bd63e5f:validators.py` — Starter хувилбар, docstring = СПЕЦИФИКАЦИ.)

### AI-ийн хариулт A — түүхий

Хариултын эхний мөр:

> Доорх тест файлыг спецификацийн дагуу бичсэн. Кодын одоогийн гаралтад тааруулаагүй.

Код блок → **засваргүйгээр** [`tests_ai/test_validators.py`](../tests_ai/test_validators.py)-д хадгалсан (commit «ajil 2a» — `git show 58122a9:tests_ai/test_validators.py`). 12 тест функц, parametrize-аар **64 тест**.

Код блокийн дараах тайлбар (түүхий):

> Тайлбар:
> - Код спецификациас зөрсөн тул `is_valid_email`-ийн дараах тестүүд одоогийн кодоор FAIL болно. Эдгээр нь кодын алдааг илрүүлж буй зөв үр дүн.
>   - `@` нэгээс олон: `a@@b.co`, `a@b@c.co` зэрэг тохиолдол False байх ёстой, код True буцаана.
>   - Домэйнд цэг байхгүй: `user@localhost`, `a.b@c` нь False байх ёстой, код True буцаана.
>   - Өмнөх хэсэг хоосон: `@b.co` нь False байх ёстой, код True буцаана.
> - `test.com`-ийн шалгалт болон `password_strength`-ийн тестүүд одоогийн кодоор PASS болно.
> - Тодорхойгүй зарим тохиолдлыг (`a@b.`, `a@.com`, том жижиг үсгийн `TEST.COM`, `x@sub.test.com`) спецификацид тодорхой заагаагүй тул тестэд оруулаагүй.
> - Ажиллуулах: `pytest tests_ai/test_validators.py -v`. Модулийг импортлохын тулд төслийн root-оос ажиллуулах эсвэл `PYTHONPATH=.` тохируулна.

**Тэмдэглэл:** AI кодыг ажиллуулаагүй ч 3 зөрүүг (дүрэм 1, 2, 3) зөв нэрлэсэн, `password_strength` зөрүүгүй гэж зөв таамагласан. Тодорхойгүй кейсүүдийг (`a@.com`, `TEST.COM`) **тестлэхээс татгалзсан** — шийдвэрийг надад үлдээсэн (README «Ажил 2»).

---

## Prompt B — ЗӨВХӨН код (docstring-гүй) → `tests_ai_code_only/`

````text
Энэ Python модульд pytest тестүүд бич: зааг утгууд, алдааны замууд, parametrize ашигла. Модулийг `import validators` гэж импортлоно; тест файл `tests_ai_code_only/test_validators.py` болно. Бүтэн тест файлыг нэг код блокоор өг.

```python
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
````

### AI-ийн хариулт B — түүхий

Код блок → засваргүйгээр [`tests_ai_code_only/test_validators.py`](../tests_ai_code_only/test_validators.py) (11 тест функц, **47 тест**).

Код блокийн дараах тайлбар (түүхий):

> Тест ажиллуулах үед `validators.py` Python path дээр байх ёстой. Төслийн язгуур хавтсаас `python -m pytest tests_ai_code_only` гэж ажиллуулна уу. Импорт алдаа гарвал `tests_ai_code_only/conftest.py` үүсгээд `sys.path`-д модулийн хавтсыг нэмнэ.
>
> Тестүүд кодын одоогийн ажиллагааг тусгасан. Эдгээр сул талууд ил харагдана:
> - `"@"` нь хүчинтэй имэйл гэж тооцогдоно.
> - `"USER@TEST.COM"` нь том жижиг үсгийг ялгадаг тул зөвшөөрөгдөнө.
> - `None` болон тоон утга `TypeError` өгнө.
>
> Эдгээрийг засахаар шийдвэл холбогдох тестүүдийг шинэчилнэ үү.

**Тэмдэглэл:** спецификаци байхгүй үед AI **кодыг oracle** болгосон: `"@"`, `"a@b"`-г «хүчинтэй» гэж assert хийсэн (тайлбартаа «сул тал» гэж мэдэрсэн ч тест нь алдааг **бэхжүүлсэн**).
