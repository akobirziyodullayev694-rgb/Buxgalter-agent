# Buxgalter AI agent (IFRS)

IFRS bo'yicha ishlaydigan buxgalter AI agent uchun Claude skillari va sub-agentlar to'plami.
Claude Code, Claude (Cowork) va `SKILL.md` formatini qo'llaydigan boshqa agentlarda ishlaydi.

## Imkoniyatlar
- **Provodkalar** — jurnal yozuvlari, hisoblangan xarajatlar (accruals), oldindan to'lovlar
- **Solishtirish** — bank, bosh kitob (GL) ↔ yordamchi kitob, farqlarning sababini topish
- **Oy yopilishi** — yopish ro'yxati, roll-forward jadvallari, farqlar tahlili va izohlari
- **Moliyaviy hisobotlar** — foyda-zarar, moliyaviy holat, pul oqimlari (IAS 1 / IFRS 18, IAS 7)
- **Audit va ichki nazorat** — nazorat testlari, tanlov, Excel modellarni tekshirish
- **Excel** — chalkash ma'lumotni tozalash va tayyor Excel hisobot yaratish

## Tuzilma
```
CLAUDE.md                 # agent ko'rsatmalari (IFRS, til, cheklovlar)
references/ifrs-mapping.md# US GAAP → IFRS moslik jadvali
.claude/agents/           # buxgalter, month-end-closer, gl-reconciler
.claude/skills/           # 16 ta skill
```

## O'rnatish
**Claude Code:** repozitoriyni klonlang va papkada `claude` ni ishga tushiring — skillar va agentlar avtomatik yuklanadi.

```bash
git clone https://github.com/<user>/buxgalter-agent.git
cd buxgalter-agent && claude
```

**Barcha loyihalar uchun:** `.claude/skills/*` ni `~/.claude/skills/` ga nusxalang.

## Manbalar va litsenziya
Skillar quyidagi ochiq manbalardan olingan va IFRS ga moslashtirilgan (batafsil: `NOTICE`):

| Manba | Skillar | Litsenziya |
|---|---|---|
| [anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins) (finance) | journal-entry, journal-entry-prep, reconciliation, close-management, financial-statements, variance-analysis, audit-support | Apache-2.0 |
| [anthropics/financial-services](https://github.com/anthropics/financial-services) | gl-recon, break-trace, accrual-schedule, roll-forward, variance-commentary, audit-xls, xlsx-author, clean-data-xls; month-end-closer va gl-reconciler agentlari | Apache-2.0 |
| [personamanagmentlayer/pcl](https://github.com/personamanagmentlayer/pcl) | accountant-expert | Apache-2.0 |

Bu loyiha Apache License 2.0 ostida tarqatiladi (`LICENSE`).

> ⚠️ Agent faqat qoralama tayyorlaydi. Provodkalar va hisobotlarni malakali buxgalter tasdiqlashi kerak.
