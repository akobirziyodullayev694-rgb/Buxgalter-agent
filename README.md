# Buxgalter AI agent (IFRS) — har qanday biznes uchun

IFRS bo'yicha ishlaydigan universal buxgalter AI agent: 109 ta skill, 3 ta agent.
Uch tilda ishlaydi: **o'zbek, rus, ingliz** (matn va ovoz).
Yakka tadbirkordan kompaniyalar guruhigacha, savdodan ishlab chiqarishgacha — istalgan tarmoq uchun.
Claude Code, Claude va `SKILL.md` formatini qo'llaydigan boshqa agentlarda ishlaydi.

## Nimalarni qiladi
| Soha | Imkoniyatlar |
|---|---|
| Kundalik hisob | Hisob-faktura, chek, bank ko'chirmasidan provodka; hisoblar rejasi; kassa; hisobdor shaxslar |
| Debitor / kreditor | Qarzdorlik, ECL (IFRS 9), mol yetkazib beruvchilar, g'aznachilik, valyuta |
| Solishtirish | Bank, GL ↔ yordamchi kitob, kompaniyalararo |
| Ish haqi | Oylik hisoblash, JShDS, ijtimoiy soliq, ta'til zaxirasi (IAS 19) |
| TMZ va tannarx | FIFO / o'rtacha, NRV, tannarx usullari, mahsulot rentabelligi |
| Aktivlar | Asosiy vositalar, nomoddiy aktivlar, ijara (IFRS 16), qadrsizlanish |
| Daromad | IFRS 15, qurilish va loyiha shartnomalari |
| Soliq | O'zbekiston soliq paketi (QQS, foyda, aylanma, JShDS, ijtimoiy), kechiktirilgan soliq, BHMS 21 moslik |
| Yopish | Oy / yil yopilishi, hisoblangan xarajatlar, roll-forward, konsolidatsiya |
| Hisobotlar | Moliyaviy hisobotlar va izohlar, IFRS 18, going concern, tahlil |
| Boshqaruv hisobi | Byudjet, farqlar tahlili, ssenariylar, baholash |
| Audit va nazorat | Audit tayyorgarligi, ichki nazorat, firibgarlikni aniqlash |
| Tarmoqlar | Chakana, restoran/mehmonxona, klinika, ta'lim, qishloq xo'jaligi, ko'chmas mulk, qurilish, IT/SaaS, e-tijorat, logistika, import-eksport, ishlab chiqarish, fintex, NNT |

## Tuzilma
```
CLAUDE.md                      # agent qoidalari va skill katalogi
references/ifrs-mapping.md     # US GAAP → IFRS moslik
references/chwezi/doctrine/    # buxgalteriya doktrinasi (chwezi skillari uchun)
.claude/agents/                # buxgalter, month-end-closer, gl-reconciler
.claude/skills/                # 109 ta skill
```

## O'rnatish
```bash
git clone https://github.com/<user>/buxgalter-agent.git
cd buxgalter-agent && claude
```
Barcha loyihalarda ishlatish uchun: `cp -r .claude/skills/* ~/.claude/skills/`

## Telegram bot
Agentni Telegram orqali ishlatish mumkin: fayl yuborasiz — Excel hisobot qaytadi.
Sozlash: [`telegram-bot/README.md`](telegram-bot/README.md) (Docker bilan 3 ta buyruq).

## Manbalar va litsenziya
| Manba | Nima olindi | Litsenziya |
|---|---|---|
| [anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins) | Finance plugin: 7 skill | Apache-2.0 |
| [anthropics/financial-services](https://github.com/anthropics/financial-services) | 8 skill, 2 agent | Apache-2.0 |
| [personamanagmentlayer/pcl](https://github.com/personamanagmentlayer/pcl) | accountant-expert | Apache-2.0 |
| [GAJETOso/financeskills](https://github.com/gajetoso/financeskills) | 27 skill (kalkulyator skriptlari va testlar bilan) | MIT |
| [peterbamuhigire/chwezi-accounting-doctrine](https://github.com/peterbamuhigire/chwezi-accounting-doctrine) | 61 skill + doktrina | MIT |
| [ramyatrouny/ifrs-skill](https://github.com/ramyatrouny/ifrs-skill) | ifrs (40 ta standart) | MIT |
| Ushbu loyiha | industry-playbooks, uzbekistan-tax-pack, payroll-accounting, source-document-bookkeeping, buxgalter agenti | Apache-2.0 |

Batafsil: `NOTICE`. Ushbu loyiha Apache License 2.0 ostida (`LICENSE`); MIT matnlari `licenses/` papkasida.

> ⚠️ Agent faqat qoralama tayyorlaydi. Provodka, soliq hisoboti va to'lovlarni malakali buxgalter tasdiqlashi shart. Soliq stavkalari `uzbekistan-tax-pack/references/rates.md` da sana bilan ko'rsatilgan — har yili yangilang.
