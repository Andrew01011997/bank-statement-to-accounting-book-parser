---
name: privatbank-income-ledger
description: Converts PrivatBank (ПриватБанк) PDF account statements of a Ukrainian sole proprietor (ФОП) into a CSV for the income ledger "Книга обліку доходів". Keeps only incoming payments, splits out payment-system commissions, and checks the result against the statement's own credit turnover. Use when the user has a PrivatBank statement PDF and wants income rows for the FOP ledger, a tax return, or a check of total income for a period.
license: MIT
---

# PrivatBank statement → FOP income ledger

Turns one or more PrivatBank statement PDFs into CSV files ready to paste into
"Книга обліку доходів" (the income ledger of a single-tax FOP).

## What it does

- Reads every transaction line of the statement (date + amount, time on the next line),
  including rows split across page breaks.
- Keeps **income only**: amounts with a minus sign (`-`, `−`, `–`) or in parentheses are dropped.
- Finds payment-system commissions in the description, e.g.
  `(сума 1000,00 грн, комісія - 15,00 грн)`, and records gross, commission and net separately.
  The ledger takes the **gross** amount (income before the bank's commission).
- Compares the parsed total with the statement's credit turnover ("Обороти по кредиту")
  and reports a mismatch. This is the main correctness signal: always show it to the user.

## How to run

Requires Python 3.10+ and `pdfplumber`:

```bash
pip install pdfplumber==0.11.4
python scripts/parse_privatbank.py <statement.pdf | folder> [more paths...] --out <output folder>
```

One CSV is written per PDF, named after it. Without `--out`, CSVs go next to each PDF.

## Output format

UTF-8 with BOM (opens correctly in Excel), comma decimals, oldest transaction first:

| Час | Дата | Сума | Комісія | Сума з врахуванням комісії |
|-----|------|------|---------|----------------------------|
| 14:05 | 03.02.2026 | 1000,00 | 15,00 | 985,00 |

`Сума` is the gross income for the ledger; `Сума з врахуванням комісії` is what was credited.

## Reporting back to the user

After running, tell the user:

1. How many income transactions were found per file and where each CSV was written.
2. Whether the control sum matched (`✓ Control sum matches`) or the difference if it did not.
   On a mismatch, advise checking the statement manually: some rows may not have been recognised.
3. Total commission and gross income, if any commission was found.
4. Any warnings printed by the parser (for example, a commission in a description
   that does not add up to the credited amount).

## Notes and limits

- Only PrivatBank statements are supported. If a PDF does not look like PrivatBank,
  the script warns and still tries; treat the result with care.
- Statements contain personal financial data: do not upload them anywhere or paste
  their content into other tools without the user's consent.
- The CSV is a draft for the ledger, not tax advice. The user is responsible for
  checking the figures before filing.
