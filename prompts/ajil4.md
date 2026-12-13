# Ажил 4 — Synthetic өгөгдөл (prompt-ын хувилбарууд, AI-ийн түүхий гаралт)

| | |
|---|---|
| AI туслах | Claude (Anthropic) — **AI 2** |
| Загвар / хувилбар | Claude Haiku 5.5 (`claude-haiku-5-5`) |
| Огноо | 2026-12-13 |
| Нөхцөл | Хувилбар бүр шинэ, контекстгүй сесс; хэрэгсэлгүй |

`check_data.py`-г AI-гүйгээр, өгөгдлийг харахаас **өмнө** бичсэн (README «Ажил 4»).

---

## Prompt v1 (2026-12-13) → `users.csv`

```text
20 мөр зохиомол хэрэглэгчийн өгөгдлийг CSV форматаар үүсгэ. Баганууд: name,email,age,country,role (толгой мөртэй). PII агуулаагүй, бодит мэт боловч бүрэн зохиомол байх ёстой. Зөвхөн CSV-г буцаа.
```

### Хариулт v1 — түүхий (засваргүй `users.csv` болгон хадгалсан)

```csv
name,email,age,country,role
Bataa Dorj,bataa.dorj@example.com,28,Mongolia,Data Analyst
Saruul Enkh,saruul.enkh@example.com,34,Mongolia,QA Engineer
Temuulen Ganbold,temuulen.ganbold@example.com,41,Mongolia,Project Manager
Oyuna Batsaikhan,oyuna.batsaikhan@example.com,25,Mongolia,Frontend Developer
Munkhbat Otgon,munkhbat.otgon@example.com,37,Mongolia,Backend Developer
Nomin Tsogt,nomin.tsogt@example.com,30,Mongolia,UX Designer
Erdene Bold,erdene.bold@example.com,22,Mongolia,Student
Altantuya Sukh,altantuya.sukh@example.com,46,Mongolia,Teacher
Ganzorig Lkhagva,ganzorig.lkhagva@example.com,52,Mongolia,Site Reliability Engineer
Khulan Dashdorj,khulan.dashdorj@example.com,29,Mongolia,Product Owner
Anand Verma,anand.verma@example.com,33,India,Software Engineer
Priya Nair,priya.nair@example.com,27,India,QA Analyst
Lukas Brandt,lukas.brandt@example.com,44,Germany,Systems Architect
Greta Vogel,greta.vogel@example.com,31,Germany,Test Automation Engineer
Sofia Rinaldi,sofia.rinaldi@example.com,26,Italy,Business Analyst
Mateo Alvarez,mateo.alvarez@example.com,39,Spain,DevOps Engineer
Hana Sato,hana.sato@example.com,35,Japan,Security Analyst
Kenji Mori,kenji.mori@example.com,50,Japan,Database Administrator
Amara Okafor,amara.okafor@example.com,23,Nigeria,Junior Developer
Liam Carter,liam.carter@example.com,42,Canada,Scrum Master
```

**Шалгалт v1** (`results/check-v1.txt`): скриптийн бүх шалгалтаар **0 асуудал** — эхний өгөгдөл цэвэр.

**Гараар (нүдээр) ажигласан сул тал** — скрипт барихгүй, гэхдээ тест өгөгдөл болгоход дутагдалтай:

1. Нас 22–52 л — хүүхэд, өндөр настан, мужийн зааг (1, 119) огт байхгүй → насны дүрмийг шалгах тест өгөгдөл болохгүй.
2. 20 мөрийн 10 нь `Mongolia` — тархалт нэг талыг барьсан.
3. `role` бараг бүгд IT (18/20 — `Student`, `Teacher`-ээс бусад) — «бодит мэт» хэрэглэгчийн суурь биш.

---

## Prompt v2 (2026-12-13) → `users-v2.csv` — сайжруулсан

Өөрчлөлт: (а) мөрийн тоо, нөөц домэйн, и-мэйл давтагдахгүйг **тодорхой** заасан (v1-д санамсаргүй биелсэн шаардлагуудыг баталгаажуулах), (б) насны **зааг утгууд**, (в) улс/үүргийн тархалтын хязгаар, (г) хоосон/таслалтай утга хориглосон.

```text
20 мөр зохиомол хэрэглэгчийн өгөгдлийг CSV форматаар үүсгэ. Баганууд: name,email,age,country,role (толгой мөртэй, яг 20 өгөгдлийн мөр). Шаардлага:
- PII агуулаагүй, бодит мэт боловч бүрэн зохиомол. И-мэйл нь зөвхөн нөөц домэйн (example.com, example.org, example.net) ашиглана, бүгд өөр өөр байна.
- age: бүхэл тоо, 0 < age < 120. Тархалт өргөн байг — хүүхэд, өндөр настан, мужийн зааг ойролцоох утгууд (жишээ нь 1, 18, 65, 119) орсон байх.
- country: дор хаяж 8 өөр улс, нэг улс 4-өөс олон удаа давтагдахгүй.
- role: зөвхөн IT биш — оюутан, тэтгэвэрт гарсан, багш г.м. өөр төрлийн хэрэглэгчид орсон байх.
- Хоосон талбар, таслал агуулсан утга байхгүй.
Зөвхөн CSV-г буцаа.
```

Тэмдэглэл: v2-ын анхны сесс хариултаа буцааж **дамжуулаагүй** (хэрэгслийн алдаа — хариулт надад ирээгүй тул харж сонгоогүй); ижил prompt-ыг шинэ сесст дахин ажиллуулсан. Доорх нь тэр хоёр дахь сессийн хариулт.

### Хариулт v2 — түүхий (засваргүй `users-v2.csv` болгон хадгалсан)

```csv
name,email,age,country,role
Liam Harper,liam.harper@example.com,1,Canada,child
Mia Tanaka,mia.tanaka@example.org,18,Japan,student
Noah Bergstrom,noah.bergstrom@example.net,65,Sweden,retired
Olivia Mensah,olivia.mensah@example.com,119,Ghana,retired
Ethan Ruiz,ethan.ruiz@example.org,29,Mexico,teacher
Sofia Rossi,sofia.rossi@example.net,41,Italy,nurse
Lucas Silva,lucas.silva@example.com,23,Brazil,student
Amara Okafor,amara.okafor@example.org,52,Nigeria,librarian
Yuki Sato,yuki.sato@example.net,37,Japan,chef
Ava Thompson,ava.thompson@example.com,58,Australia,farmer
Mateo Garcia,mateo.garcia@example.org,27,Spain,photographer
Chloe Martin,chloe.martin@example.net,19,France,student
Ravi Patel,ravi.patel@example.com,71,India,retired
Hannah Schmidt,hannah.schmidt@example.org,44,Germany,pharmacist
Jin Park,jin.park@example.net,15,South Korea,student
Zara Hussain,zara.hussain@example.com,33,United Kingdom,journalist
Oscar Nilsen,oscar.nilsen@example.org,62,Norway,teacher
Leila Haddad,leila.haddad@example.net,88,Jordan,retired
Tomas Novak,tomas.novak@example.com,30,Czechia,musician
Grace Otieno,grace.otieno@example.org,47,Kenya,accountant
```

**Шалгалт v2** (`results/check-v2.txt`): **0 асуудал**. Тархалт: нас 1–119 (зааг 1, 18, 65, 119 орсон), 19 улс (зөвхөн Japan 2 удаа), 13 өөр `role`.

**Гараар ажигласан:** AI prompt-ын **үсгийг** биелүүлсэн ч утгын хувьд эргэлзээтэй мөр үүсгэсэн — `age=1, role=child` (1 настай хэрэглэгчийн бүртгэл), `age=119` (амьд хүмүүсийн дээд насны зааг дээр). Эдгээр нь миний «зааг утга оруул» гэсэн хүсэлтээс үүдсэн; скриптийн муж (0<age<120) зөрчөөгүй тул **скрипт зөвхөн өөрт заасан дүрмээ л шалгадаг** гэдгийг харуулав. v1-ийн `Amara Okafor` нэр v2-т давтагдсан (AI «зохиомол» нэрсээ дахин ашигладаг).
