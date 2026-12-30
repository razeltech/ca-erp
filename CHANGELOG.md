# Changelog

## v5.1 (December 2026)

Asked for by a CA who reviewed the app: a bank balance you can check yourself.

- **Bank and cash balance** on the Expenses page. Enter your opening balance once. Every payment you record adds to it and every expense takes from it. Cash is kept apart from money in the bank.
- **Check with my bank:** type the balance your bank shows. The app says if it matches. If not, it shows the gap, what usually causes it, and which entries to look at first.
- **Passbook** for bank and for cash, with a running balance and a tick for each entry you have seen in your statement.
- **Other money in or out:** your own money, loans, cash deposited or withdrawn. These change the balance but not your profit.
- The year-end pack gains a bank book, a cash book and the closing balances. The assistant answers "What is my bank balance?".

## v5.0 (December 2026)

The complete version. From here on: fixes and due dates only, guided by the people who use it.

- **Several items on one bill,** each with a quantity and rate. The total is worked out for you.
- **GST rate kept on each invoice,** so a new rate, or registering for GST later, does not change old bills, profit or the year-end pack.
- **GST limit warning** when your billing for the year nears the registration limit, if you are not registered.
- **Your logo, signature and Udyam (MSME) number** on bills.
- Every GST bill now adds up to the paisa.
- The README and website explain how it works without internet, how the built-in assistant understands you without AI, and what AI adds.
- On a phone, the website's walkthrough now shows the app on a phone, with phone screenshots.

## v4.8 (December 2026)

Bills for clients who deduct TDS, and one file for the year end.

- **Expected TDS:** set the TDS % once on a client. Their bills show the total, less TDS, and the net payable. The QR code, reminders and statements ask for the net amount. TDS is worked out on the amount before GST. You can set a different % on one invoice.
- **Recording the payment** fills in the TDS for you. The assistant does the same when the amount you type is the net amount.
- **On your bills:** your PAN, your bank details for NEFT or IMPS, and "Not registered under GST. No GST charged." if that applies to you. Add them in Settings. If you have no UPI ID, messages carry the bank details.
- **TDS by client** on the Fees page, for each financial year, with the client's PAN and TAN and what is still expected, to check against Form 26AS.
- **Year-end pack:** one Excel file with a summary, invoices, receipts, TDS by client, expenses and GST by month. Find it in Expenses and in Settings.
- Your bank details are hidden from AI, like phone and tax numbers.

## v4.7 (December 2026)

Due dates that can be corrected for everyone, and clear terms.

- **Published due-date changes:** when Razel Tech publishes an extension, the app picks it up by itself while online. The calendar, reminders and work cards follow the new date, and the daily briefing says so.
- **Deadlines lists each change** with its notification and a link. A date you set yourself always wins, and you can go back to the usual date.
- The list shows the day the official portals were last checked, and warns when that is over 45 days ago.
- Website brought up to date: new screenshots, features, questions and samples for other businesses.
- **Terms and privacy** page, linked from the welcome screen, Settings and the website.
- Files in this project are sorted into folders, with the automatic tests included.

## v4.6 (December 2026)

Part payments.

- **Record what actually came in:** an invoice can be paid in several parts. Fees, Dashboard, reminders, QR codes and statements ask only for the balance.
- **TDS:** enter the TDS a client deducted and the invoice closes correctly. Fees shows the year's total to check against Form 26AS. TDS is not counted as money collected.
- **Close with a discount:** give up a small remainder and close the invoice.
- **A receipt for each payment,** showing what was received and the balance due. Receipt messages in English, Hindi and Telugu mention the balance.
- **By typing:** "Ravi paid 5000", or "Ravi paid 9000 tds 1000". The card shows what will still be due before you save.
- Each payment can be undone on its own. An amount larger than the balance is refused. The Excel export has new columns for received, TDS, discount and balance.
- Payments recorded in earlier versions are kept as they are.
- Fix: when a form opened from the Assistant, the cursor could jump back to the chat box while you typed.

## v4.5 (December 2026)

An assistant that makes entries, and the right GST returns for each client.

- **Type it, check it, save it:** "spent 500 on petrol", "Ravi paid 3500", "add client Ravi, GST, 1500 a month", "GSTR-1 filed for Ravi", "Ravi sent bank statement". Works offline in English, without AI. Nothing is saved until you confirm, and the latest entry can be undone.
- **Paste a WhatsApp message:** a new person becomes an inquiry, an existing client's message becomes work for them.
- **With AI connected:** longer or mixed sentences become several entries at once, and a photo of a bill becomes an expense. Photos are sent whole, so the app asks first.
- **GST filing type per client:** regular monthly, regular quarterly (QRMP) or composition. Each client now gets only the returns that apply. Clients with no type set are treated as monthly, and the Dashboard asks you to choose.
- New due dates: quarterly GSTR-1 and GSTR-3B, PMT-06 and GSTR-4. Quarterly GSTR-3B uses the 22nd; it is the 24th in some states.
- Documents for quarterly and composition clients are asked for by quarter.
- Not yet possible: recording a part payment.

## v4.4 (December 2026)

Bring any AI key, and documents that reset for each filing period.

- **Any AI provider:** Claude, ChatGPT, Gemini, Groq, OpenRouter, Ollama, or any OpenAI-compatible address. Paste a key and click Connect: the app picks a model and tests it. Each provider keeps its own key.
- **Private details stay here:** phone numbers, emails, UPI IDs, PAN and GSTIN are replaced before anything is sent, then put back in the answer. Before this version, polishing a message sent your firm's phone and UPI ID with it.
- **Safer polishing:** an AI message that changes an amount, or drops the client's name, phone or UPI ID, is rejected and your original is kept.
- **Assistant:** facts such as who owes money still come from the app itself. Open questions and letters go to the AI, which remembers the last few messages of the chat.
- **Fix: monthly documents.** Bank statements, invoices and other repeating papers are now ticked for each month (or each year for ITR and ROC), so last month's tick no longer counts for this month. Late months are listed first, and reminders name the month. Existing ticks count for the current period.
- Choose which documents repeat in Settings: put * after the name.

## v4.3 (December 2026)

For any service business, not only CAs.

- **Business profiles:** choose CA practice, freelancer or agency, repair or contract work, coaching, or other service business. The wording, services, messages, sample data and bill follow the choice. Change it any time in Settings. The CA profile keeps its wording and due dates.
- **Expenses and profit:** record what you spend and see profit by month and financial year, for every profile. GST included in your fees is left out of profit. Export to Excel (CSV).
- **Schedule** (service businesses): repeating work, such as a monthly visit, creates its own jobs and reminders.
- **GST in setup:** say whether you are registered. A business that isn't gets a plain bill with no GST.
- Close my day asks about expenses. The assistant answers "What is my profit this month?".
- Clients whose open job is waiting for documents now get a reminder in the Outbox even when no due date is near.

## v4.2 (December 2026)

A clear start and end to every day.

- **Welcome and setup:** first-time screens for your firm, your services, a sign-in PIN, a save folder and your clients. Or look around with sample clients, or restore a backup.
- **Start my day:** record payments, send messages one at a time, invoice finished work, then choose today's jobs. Steps with nothing to do are skipped.
- **Close my day:** see what was collected, sent, filed and invoiced. Unfinished jobs carry to tomorrow, with a note for yourself and a backup.
- **Sign-in screen** greets you by name. With a PIN set, you can sign out when you close the day.
- **Always up to date:** the installed app checks for a new version when it opens, reconnects or comes back into view. It updates by itself if you have just opened it, otherwise it asks first. Offline use is unchanged.
- Due dates for services you don't offer are switched off during setup.

## v4.1 (December 2026)

One connected path from first inquiry to money received.

- **Quotes:** quote a fee from any inquiry or client, once or monthly / quarterly / yearly. Unanswered quotes return to the Outbox every 4 days until they expire.
- **Accepted:** one click makes the client, starts the job and carries the agreed fee. A repeating fee sets up the recurring invoice.
- **Filed leads to invoice:** marking a job filed opens the invoice with the amount filled in. Clients on a recurring fee are not asked. Finished jobs with no invoice are flagged on the Dashboard until billed or marked "No charge".
- **Paid leads to receipt:** recording a payment offers the receipt message and the printed receipt.
- **Client timeline:** click a client to see the next step, every job's progress and the full history.
- **Next step** on every client card.
- Inquiries can be marked Lost and reopened. An inquiry from a phone number you already have can join that client.
- New quote, invoice and receipt messages in English, formal English, Hindi and Telugu.
- The assistant answers "What is not invoiced?" and "Which quotes are open?".

## v4.0.1 (December 2026)

- Website redesigned as a scroll story: scattered notes in the hero follow the mouse and gather into the app as you scroll; six short steps then light up the exact part of each screen (briefing, outbox, language, work board, UPI QR, saved files).
- Story steps now play on a laptop, with hand-written callout notes and a dashed line pointing at the exact spot on each screen.
- Pricing set from a market check: Free with every feature, Pro ₹999 a year.
- SEO: structured data linking Practice Hub to the Razel Tech organization (app, FAQ, breadcrumbs), `llms.txt`, favicons in every size, and Practice Hub listed on razeltech.github.io and in its root sitemap.

## v4.0 (December 2026)

- **Website:** a landing page (`index.html`) with a feature tour, message samples, pricing and FAQ. The app itself is now `app.html`. Link previews for WhatsApp, Telegram, LinkedIn and X.
- **Work tracker:** a board of every filing due in 30 days (waiting for documents → ready → in progress → filed), with acknowledgement numbers, a filing-confirmation message in four languages and custom tasks. Deadline alerts skip clients already marked filed.
- **Due-date extensions:** extend any deadline in one click. Reminders, work cards and the calendar follow the new date; undo any time.
- **Recurring fees:** monthly, quarterly or yearly retainers raise their own invoices, labelled by period. Pause and resume.
- **UPI QR codes:** scan-to-pay QR for the exact amount on unpaid invoices, statements and the Fees screen. Generated offline.
- **Client statements:** running ledger with balance due; print it or send it on WhatsApp.
- **Import clients from Excel:** `.xlsx`, CSV or pasted rows, with automatic column matching and duplicate checks.
- **PIN lock** with idle auto-lock.
- **Installable app:** works offline once installed from the website, with shortcuts to the Outbox and Fees.
- **GST invoices:** IGST for clients in another state, CGST + SGST for the same state, place of supply, optional SAC code, client state field. Invoice numbers restart every financial year and invoices keep their issue date.
- **Phones:** tables become cards on small screens; dashboard cards sit two per row.
- **Fixes:** WhatsApp numbers written with a leading `0` or `00` now open the right chat. **Erase all** unlinks the auto-save folder first, so an empty copy never overwrites your saved data.

## v3.0 (December 2026)

- **Works without an API key:** offline message templates in English, formal English, Hindi and Telugu, and a built-in assistant that answers questions about clients, fees, collections and deadlines.
- **Optional AI:** free local AI through Ollama, or your own Claude key. Adds a "Polish with AI" button on messages.
- **Setup and branding:** first-run setup card, demo data and app icon.
- **Clients:** full add/edit form (PAN, GSTIN, language, services, notes) and search.
- **Services:** editable services and document checklists; new inquiries are tagged with them automatically.
- **Deadlines:** CMP-08, GSTR-9, Form 16, tax audit, DIR-3 KYC, LLP Form 11 and Form 8 added. Rules can be switched off and custom rules added.
- **Fees:** edit fees, record payments (date, mode, reference), print tax invoices and receipts with GST breakup and the amount in words, and automatic invoice numbers.
- **Data:** auto-save to a linked folder with daily backups, CSV export, backup reminders.
- Copy button on every message, Ctrl + K search.
- Data from v2 carries over automatically when opened in the same browser.

## v2

- Dashboard, Outbox, Inquiries, Clients, Deadlines, Fees, and an AI copilot (Claude key required).

## v1

- First version.
