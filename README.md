<p align="center"><img src="favicon.svg" width="96" alt="Practice Hub logo"></p>

<h1 align="center">Practice Hub</h1>
<p align="center"><b>Practice management for CAs, tax consultants and GST practitioners.</b><br>
Clients, documents, deadlines, fees, invoices and WhatsApp reminders in one file.<br>
Works offline, needs no login and no API key, and your data stays on your computer.</p>

<p align="center">by <b>Razel Tech</b></p>

---

## What it does

Every morning, Practice Hub tells you **who to chase and what to say**:

| Area | What you get |
|---|---|
| **Dashboard** | Today's plan: overdue fees, deadlines this week, clients with missing documents, new inquiries. |
| **Outbox** | Ready-to-send messages for every client who needs one. Click **WhatsApp**, **Email** or **Copy**. Messages are available in English, formal English, Hindi or Telugu. |
| **Inquiries** | Log new leads. Each one is tagged (ITR / GST / TDS / ROC...) automatically and gets a reply drafted for it. |
| **Clients** | PAN, GSTIN, phone, email, preferred language, services and notes, plus a document checklist for each service. Includes search. |
| **Deadlines** | GST, TDS, income-tax and ROC due dates, with the clients each one affects. Turn off the ones you don't need and add your own. |
| **Fees** | Track what's billed and what's received. Record payments (date, UPI/cash/bank, reference). Print a **tax invoice** or **receipt** with GST breakup and the amount in words. Invoice numbers are automatic (`INV/2026-27/001`). |
| **Assistant** | Ask in plain English, e.g. *"What should I do first today?"*, *"Who owes me money?"*, *"How much did I collect this month?"*, *"Draft a reminder for Amit in Telugu"*. Works **without AI**. |
| **Search** | Press **Ctrl + K** anywhere to jump to a client, lead or screen. |

## Getting started (2 minutes)

1. **Double-click `index.html`.** It opens in your browser. Chrome or Edge is recommended.
2. Fill in the setup card: firm name, phone, UPI ID and GST %. Or click **Try with demo data** to explore first.
3. Go to **Settings → Data → Link a folder (auto-save)** and pick a folder, for example `Documents\Practice Hub Data`.
   From then on every change is saved to that folder automatically, with a dated backup each day.
4. Add your clients and fees. The Outbox and Dashboard fill themselves.

There's nothing to install and no account to create.

## Your data and privacy

- All data stays **on your computer**. Nothing is uploaded anywhere unless you switch on the optional Claude AI (see below).
- Data is kept in the browser and also, once you link a folder, in:
  - `ca-hub-data.json`, the live data
  - `Backups\ca-hub-YYYY-MM-DD.json`, one backup per day
- **Settings → Export backup** downloads a full backup file. **Restore backup** loads it back, on this or another computer.
- **Settings → Clients → Excel (CSV)** and **Fees → Excel (CSV)** export your data for Excel.
- The app reminds you if you haven't backed up in a while.

> **Don't clear browser data for this page without a backup.** If you've linked a folder, your data is safe in that folder anyway.

## AI (optional, never required)

Everything works without AI. If you want messages reworded more naturally, open **Settings → Assistant & AI** and choose one:

| Option | Cost | Privacy | Setup |
|---|---|---|---|
| **None** (default) | Free | Nothing leaves your PC | None. The built-in templates and assistant work offline. |
| **Ollama** | Free | Runs on your own PC, nothing sent online | Install [Ollama](https://ollama.com), run `ollama pull llama3.2`, set the environment variable `OLLAMA_ORIGINS=*`, and restart Ollama. |
| **Claude** | Pay per use | Client details are sent to Anthropic | Paste your own API key. Only use this on your own PC. |

With AI turned on, a **Polish with AI** button appears on each message, and the assistant can answer open-ended questions.
Backups and exports **never** include your API key.

## Built-in deadlines

GSTR-1 · GSTR-3B · CMP-08 · GSTR-9 · TDS/TCS deposit · TDS return (quarterly) · Form 16 · Advance tax · ITR (non-audit and audit) · Tax audit report · AOC-4 · MGT-7 · DIR-3 KYC · LLP Form 11 · LLP Form 8

> Due dates follow the usual statutory calendar. **The government often extends them.** Check the official notifications and add a custom rule or adjust the date when an extension is announced.

## Customising

- **Services and document checklists:** Settings → Services & document checklists. Add things like *Payroll*, *Audit* or *Trademark* with their own document lists. New inquiries are tagged with these too.
- **Message tone and language:** set a default language per client, or switch any single message in the Outbox.
- **Custom deadlines:** Deadlines → Add your own deadline, e.g. *PF return on the 15th*.

## Moving from the older version

If you used `ca-practice-hub2.html`, open this one in **the same browser**. Your clients, fees and settings load automatically.
To move to a different computer or browser, use **Export backup** in the old version and **Restore backup** in this one.

## Browser support

| Browser | Works | Auto-save to a folder |
|---|---|---|
| Chrome, Edge, Brave (Windows / Mac / Linux) | ✅ | ✅ |
| Firefox, Safari | ✅ | ❌ Use Export backup instead |
| Phone browsers | ✅ (basic) | ❌ |

## FAQ

**Is this filing software?** No. It doesn't file returns on the GST or income-tax portals. It organises the work around filing: who to chase, what's due and who has paid.

**Can two people use it?** Each copy is single-user. To share, export from one computer and import on the other. Multi-user sync is on the roadmap.

**Does WhatsApp send messages automatically?** No. Clicking **WhatsApp** opens the chat with the message filled in, and you press send. This keeps your number safe from spam blocks.

**Where's the data if I lose the browser?** In your linked folder (`ca-hub-data.json` and `Backups\`), or in any export file you've saved.

## Files in this folder

| File | Purpose |
|---|---|
| `index.html` | The whole app, a single file with no dependencies |
| `favicon.svg` | App icon (also embedded inside `index.html`) |
| `README.md` | This guide |
| `PRODUCT.md` | Product positioning, pricing ideas and roadmap |
| `CHANGELOG.md` | Version history |

---

© 2026 Razel Tech. All rights reserved.
