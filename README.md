<p align="center"><img src="assets/icons/favicon.svg" width="96" alt="Practice Hub logo"></p>

<h1 align="center">Practice Hub</h1>
<p align="center"><b>Practice management for CAs, tax consultants and small service businesses.</b><br>
Clients, documents, deadlines, fees, invoices and WhatsApp reminders in one file.<br>
Works without internet, needs no login and no AI key, and your data stays on your computer.</p>

<p align="center"><b><a href="https://razeltech.github.io/ca-erp/">Website</a></b> · <b><a href="https://razeltech.github.io/ca-erp/app.html">Open the app</a></b> · <b><a href="https://razeltech.github.io/ca-erp/app.html?demo">Try with demo data</a></b></p>

<p align="center">Version 5.1 · by <b>Razel Tech</b></p>

---

## What it does

Every morning, Practice Hub tells you **who to chase and what to say**:

| Area | What you get |
|---|---|
| **My day** | **Start my day** walks you through payments, messages, invoices and today's jobs. **Close my day** sums it up, carries unfinished jobs to tomorrow and saves a backup. |
| **Dashboard** | Today's plan: overdue fees, deadlines this week, clients with missing documents, new inquiries. |
| **Outbox** | Ready-to-send messages for every client who needs one. Click **WhatsApp**, **Email** or **Copy**. Messages are available in English, formal English, Hindi or Telugu. |
| **Work** | A board for every filing due in the next 30 days: *waiting for documents → ready → in progress → filed*. Cards move by themselves as documents arrive. **Mark filed** records the date and acknowledgement / ARN / SRN and drafts a confirmation message for the client. Add your own tasks too. |
| **Inquiries and quotes** | Log new leads. Each one is tagged (ITR / GST / TDS / ROC...) automatically and gets a reply drafted for it. Click **Quote** to send a fee, then **Accepted** to make the client and start the job with that fee. |
| **From filed to paid** | **Mark filed** opens the invoice with the amount filled in, and recording the payment offers the receipt. Finished jobs with no invoice stay flagged until you bill them. |
| **Client timeline** | Click a client's name for their next step, each job's progress and the full history. |
| **Clients** | PAN, GSTIN, phone, email, preferred language, services and notes, plus a document checklist for each service. Includes search. |
| **Deadlines** | GST, TDS, income-tax and ROC due dates, with the clients each one affects and how many have filed. Turn off the ones you don't need and add your own. When the government extends a date, click **Extend**, and every reminder and work card follows the new date. |
| **Fees** | Track what's billed and what's received. Record full or part payments (date, UPI/cash/bank, TDS deducted, reference); reminders then ask only for the balance. Print a **tax invoice** or **receipt** with GST breakup and the amount in words. Put several items on one bill with quantity and rate. Invoice numbers are automatic and restart every financial year (`INV/2026-27/001`). |
| **TDS** | Set the TDS % a client deducts. Bills show the net payable, the QR and reminders ask for that amount, and a yearly table lists TDS by client to check against Form 26AS. |
| **GST invoices** | Supplier and client GSTIN, SAC code, place of supply, CGST + SGST for the same state or IGST for another state, amount in words. Unpaid invoices carry a **UPI QR code** for the exact amount, and your PAN and bank details if you add them. Not registered for GST? The bill can say so, and the app warns you as your yearly billing nears the registration limit. Add your logo, signature and Udyam number too. |
| **UPI QR** | Click **QR** on any fee to show a scan-to-pay code that opens GPay, PhonePe or Paytm with the amount and invoice number filled in. Made inside the app, offline. |
| **Expenses and profit** | Record what you spend and see what you keep, by month and financial year. A simple view of cash in and out, not a set of accounts. |
| **Bank and cash balance** | Enter your opening balance once. Payments add to it and expenses take from it, with cash kept apart from the bank. Includes a passbook with a running balance and a tick for entries seen in your statement, plus other money in or out (own money, loans, cash deposits or withdrawals) that change the balance without affecting profit. **Check with my bank** compares it with your real balance and shows what to look at when they differ. |
| **Year-end pack** | One Excel file for a financial year: summary, invoices, receipts, TDS by client, expenses, GST by month, bank book, cash book and closing balances. |
| **Business profiles** | Not a CA? Choose freelancer, repair, coaching or another service business during setup, or later in Settings. Filings become jobs and tax terms disappear. |
| **Recurring fees** | Monthly, quarterly or yearly retainers (e.g. *GST filing ₹1,500/month*) raise their own invoice on the right day. Pause and resume any time. |
| **Client statement** | A running ledger of invoices and payments with the balance due. Print it (with a QR for the balance) or send the summary on WhatsApp in the client's language. |
| **Import from Excel** | Bring in your existing client list from `.xlsx`, `.csv` or pasted rows. Columns are matched automatically and duplicates (same PAN, GSTIN or phone) are skipped. |
| **PIN lock** | Settings → Security. Hides everything behind a PIN, with auto-lock after a few idle minutes. |
| **Install as an app** | On the website, click **Install app** in Chrome or Edge, or *Add to Home Screen* on a phone. It opens in its own window and works offline. |
| **Assistant** | Ask in plain English, e.g. *"What should I do first today?"*, *"Who owes me money?"*, *"Draft a reminder for Amit in Telugu"*. Works **without AI**. [How it understands you](#the-assistant-how-it-understands-you-without-ai). |
| **Entries by typing** | In the Assistant, type *"spent 500 on petrol"*, *"Ravi paid 3500"* or *"GSTR-1 filed for Ravi"*, or paste a WhatsApp message. Check the card and click **Save**. With AI connected it also reads bill photos. |
| **Search** | Press **Ctrl + K** anywhere to jump to a client, lead or screen. |

## Getting started (2 minutes)

1. **Open <https://razeltech.github.io/ca-erp/app.html>**, or double-click `app.html` in this folder. Chrome or Edge is recommended.
2. Click **Set up my practice** and follow the screens: firm details, services, sign-in PIN and save folder. Or click **Look around with sample clients** to explore first. If you charge GST, add your GSTIN and rate in **Settings**.
3. If you skipped the save folder, go to **Settings → Data → Link a folder (auto-save)** and pick a folder, for example `Documents\Practice Hub Data`.
   From then on every change is saved to that folder automatically, with a dated backup each day.
4. Add your clients and fees. Then click **Start my day** each morning and **Close my day** when you finish.

There's nothing to install and no account to create.

## Your data and privacy

- All data stays **on your computer**. Nothing is uploaded anywhere unless you connect an online AI (see [Adding AI](#adding-ai-optional)).
- Data is kept in the browser and also, once you link a folder, in:
  - `ca-hub-data.json`, the live data
  - `Backups\ca-hub-YYYY-MM-DD.json`, one backup per day
- **Settings → Export backup** downloads a full backup file. **Restore backup** loads it back, on this or another computer.
- **Clients → Import** brings in a client list from Excel (`.xlsx`) or CSV.
- **Settings → Clients → Excel (CSV)** and **Fees → Excel (CSV)** export your data for Excel.
- The app reminds you if you haven't backed up in a while.
- The website and installed versions update by themselves when you are online. Your data is kept. A copy of `app.html` opened as a file does not update.
- The website version is the same file: it has no server, no analytics and no login. Your data lives only in the browser you open it in.
- The PIN is stored separately from your data, as a salted hash, and is never part of a backup file.

> **Don't clear browser data for this page without a backup.** If you've linked a folder, your data is safe in that folder anyway.

## Using it without internet

Practice Hub is one file that runs inside your browser. There is no server behind it, so there is nothing to connect to.

**Three ways to have it offline. Pick one:**

1. **Install it (best).** Open the [website](https://razeltech.github.io/ca-erp/app.html) once in Chrome or Edge and click **Install app**. On a phone, choose *Add to Home Screen*. It gets its own icon and opens with or without internet.
2. **Just open the website once.** The browser keeps a copy. The same address opens next time even with no connection.
3. **Download the file.** Save `app.html` to your computer or a pen drive and double-click it. This copy never updates by itself.

**What works with no internet:** everything inside the app.

- The daily plan, clients, checklists, jobs and deadlines
- Bills, receipts and statements, printed or saved as PDF
- UPI QR codes, which are drawn inside the app
- Every reminder, written in English, Hindi or Telugu
- The assistant, and entries by typing
- Excel import, Excel exports and the year-end pack
- Saving to your folder, and backups

**What needs internet:**

| Needs internet | Why |
|---|---|
| Sending a message | The app writes the message. WhatsApp or your email app sends it. Offline, use **Copy** and send it later. |
| Updates and due-date changes | Picked up by themselves the next time you are online. |
| Online AI (ChatGPT, Claude, Gemini and others) | Only if you connect one. Ollama runs on your own computer and needs no internet. |

## The assistant: how it understands you without AI

The built-in assistant is **not AI**. It is a set of rules inside the app, so it is instant, free, private and works offline. Nothing you type leaves your device.

**How it reads a sentence.** It looks for a few things:

| It looks for | Examples it understands |
|---|---|
| A name from your own clients and inquiries | *Rohit*, *Amit Traders* |
| A word that says what happened | *paid*, *spent*, *bill*, *filed*, *sent*, *add client*, *inquiry*, *add job* |
| An amount | *3500*, *₹1,200*, *rs 500*, *5k*, *2 lakh* |
| A date | *today*, *yesterday*, *5 Dec*, *12/01*, *by next Monday*, *in 3 days* |
| How it was paid | *UPI*, *GPay*, *cash*, *cheque*, *NEFT*, *card* |
| How often | *monthly*, *quarterly*, *yearly* |
| A phone number or email | *9876543210* |

**To record something, type it like a message:**

| You type | What it prepares |
|---|---|
| `Rohit paid 3500 by UPI yesterday` | A payment on Rohit's unpaid invoice |
| `spent 500 on petrol` | An expense under Travel |
| `bill Rohit 3500 for ITR filing by 5 Jan` | A new invoice |
| `add client Ravi Kumar 9876543210, GST, 1500 monthly` | A client with a monthly fee |
| `GSTR-1 filed for Amit` | That job marked done |
| `Rohit sent bank statement` | That document ticked |
| `inquiry from Meena 9876543210, needs GST` | A new inquiry. A pasted WhatsApp message from a new person works too. |
| `add job revised ITR for Rohit by next Monday` | A new job |

**Nothing is saved until you say so.** The assistant shows a card with what it understood. Check it, change it if needed, and click **Save**. **Undo** takes it back.

**To ask something, use plain words.** The answers are worked out from your own records:

- *What should I do first today?*
- *Who owes me money?* · *How much did I collect this month?* · *What is my profit?* · *What is my bank balance?*
- *Who has missing documents?* · *What is not filed yet?* · *What is not invoiced?*
- *GST deadlines* · *Which quotes are open?*
- *Rohit* (everything about one client)
- *Draft a reminder for Amit in Telugu*

**What it cannot do without AI:**

- Understand sentences typed in Hindi or Telugu. Type in English; it can still *write* the message in Hindi or Telugu.
- Answer open questions such as *"Why is my profit low?"*, or give advice.
- Write a letter from scratch, or read a photo of a bill.

If it does not understand, it shows the list of sentences it knows.

## Adding AI (optional)

Everything above works without AI. Connect one only if you want more:

- **Open questions and letters:** ask anything about your work in your own words.
- **Polish with AI:** a button on each message rewrites it to sound more natural.
- **Bill photos:** take a photo of a bill and it fills in the expense for you to check.
- **Messy sentences:** entries the built-in rules cannot follow.

**How to connect:** open **Settings → Assistant & AI**, choose one, paste your key and click **Connect**.

| Option | Cost | Privacy | Setup |
|---|---|---|---|
| **Off** (default) | Free | Nothing leaves your device | None |
| **Ollama** | Free | Runs on your own PC. Nothing is sent online. | Install [Ollama](https://ollama.com), run `ollama pull llama3.2`, set the environment variable `OLLAMA_ORIGINS=*`, and restart Ollama. |
| **Claude, ChatGPT, Gemini, Groq, OpenRouter** | Set by the provider, on your own account | See below | Paste your own API key. Only do this on your own device. |
| **Other** | Depends on the service | Goes to the address you enter | Any OpenAI-compatible address, such as LM Studio on your PC. |

**What an online AI receives:** your question, and the client names, work, amounts and dates needed to answer it. Phone numbers, emails, UPI IDs, bank details, PAN, TAN and GSTIN are replaced with placeholders before anything is sent, and put back in the answer. A bill photo is sent whole, so the app asks first.

Even with AI on, simple questions and entries are still answered by the built-in assistant, so they stay instant and private. The AI can never save anything by itself: you confirm every entry. Its answers can be wrong, so check them.

Backups and exports **never** include your API key.

## Built-in deadlines

GSTR-1 and GSTR-3B (monthly or quarterly) · PMT-06 · CMP-08 · GSTR-4 · GSTR-9 · TDS/TCS deposit · TDS return (quarterly) · Form 16 · Advance tax · ITR (non-audit and audit) · Tax audit report · AOC-4 · MGT-7 · DIR-3 KYC · LLP Form 11 · LLP Form 8

> Due dates follow the usual statutory calendar. **The government often extends them.** Check the official notifications and click **Extend** on that deadline when an extension is announced. Changes published by Razel Tech are applied by themselves when you are online, and are listed under **Deadlines**.

## Customising

- **Services and document checklists:** Settings → Services & document checklists. Put * after a document you need again for every month or year. Add things like *Payroll*, *Audit* or *Trademark* with their own document lists. New inquiries are tagged with these too.
- **Message tone and language:** set a default language per client, or switch any single message in the Outbox.
- **Custom deadlines:** Deadlines → Add your own deadline, e.g. *PF return on the 15th*.

## Moving from the older version

Data from v3 (when the app was called `index.html`) loads automatically when you open `app.html` in the same browser from the same place. If you used `ca-practice-hub2.html`, open this one in **the same browser**. Your clients, fees and settings load automatically.
To move to a different computer or browser, use **Export backup** in the old version and **Restore backup** in this one.

## Browser support

| Browser | Works | Auto-save to a folder |
|---|---|---|
| Chrome, Edge, Brave (Windows / Mac / Linux) | ✅ | ✅ |
| Firefox, Safari | ✅ | ❌ Use Export backup instead |
| Phone browsers (Android, iPhone) | ✅ Installable to the home screen | ❌ Use Export backup instead |

## FAQ

**Is this filing software?** No. It doesn't file returns on the GST or income-tax portals. It organises the work around filing: who to chase, what's due and who has paid.

**Can two people use it?** Each copy is single-user. To share, export from one computer and import on the other. Multi-user sync is on the roadmap.

**Does WhatsApp send messages automatically?** No. Clicking **WhatsApp** opens the chat with the message filled in, and you press send. This keeps your number safe from spam blocks.

**Where's the data if I lose the browser?** In your linked folder (`ca-hub-data.json` and `Backups\`), or in any export file you've saved.

## Files in this folder

| File | Purpose |
|---|---|
| `app.html` | The whole app, a single file with no dependencies |
| `index.html` | The website / landing page |
| `manifest.webmanifest`, `sw.js` | Let the app install and work offline when opened from the website |
| `og-image.jpg` | Picture shown when the link is shared on WhatsApp, Telegram, LinkedIn, etc. |
| `terms.html` | Terms of use, privacy and due-date disclaimer |
| `data/due-dates.json` | Published due-date changes. How to edit it: `docs/DUE-DATES.md` |
| `llms.txt` | Helps AI search engines describe Practice Hub (the Google sitemap lives at razeltech.github.io/sitemap.xml) |
| `assets/icons/` | App, browser and search-result icons |
| `assets/site/` | Screenshots used on the website (`m-` files are the phone versions) |
| `tests/` | Automatic checks. Run `python tests/run.py` |
| `CHANGELOG.md` | Version history |

`app.html`, `index.html`, `sw.js`, `manifest.webmanifest` and `og-image.jpg` must stay in this main folder. Installed apps and shared links use those addresses.

---

© 2026 Razel Tech. All rights reserved.
