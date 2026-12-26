# Changing due dates for every user

When the government extends a date, edit [`data/due-dates.json`](../data/due-dates.json) and push. Installed and website copies pick it up within a few hours of being online. Reminders, work cards and the calendar then follow the new date.

**Only add a date you have read in the official notification** (CBIC, CBDT or MCA). Do not copy dates from news sites.

```json
{
  "format": 1,
  "checked": "2027-01-05",
  "changes": [
    {
      "rule": "gstr9",
      "from": "2026-12-31",
      "to": "2027-01-31",
      "note": "CBIC Notification No. __/2026",
      "link": "https://www.cbic.gov.in/..."
    }
  ]
}
```

The dates above only show the format. They are not a real extension.

| Field | Meaning |
|---|---|
| `checked` | The last day you checked the official portals. Update it even when nothing changed. Users see it, and are warned when it is over 45 days old. |
| `rule` | Which filing (codes below) |
| `from` | The usual due date. For a monthly filing this picks the month: `"2026-12-20"` changes only the GSTR-3B due on 20 December. |
| `to` | The new due date |
| `note` | Notification number, shown to the user |
| `link` | Official page. Must start with `https://` |

Before pushing, run `python tests/run.py`. It fails if a date does not match the filing or the file has a mistake. The app ignores any line it cannot match.

A date the user has set by hand always wins over this file.

| Code | Filing | Code | Filing |
|---|---|---|---|
| `0` | GSTR-1 monthly | `3` | TDS return |
| `1` | GSTR-3B monthly | `f16` | Form 16 |
| `gstr1q` | GSTR-1 quarterly | `4` | Advance tax |
| `gstr3bq` | GSTR-3B quarterly | `5` | ITR, non-audit |
| `pmt06` | PMT-06 | `6` | ITR, audit |
| `cmp08` | CMP-08 | `tar` | Tax audit report |
| `gstr4` | GSTR-4 | `7` | AOC-4 |
| `gstr9` | GSTR-9 | `8` | MGT-7 |
| `2` | TDS / TCS deposit | `dir3` | DIR-3 KYC |
| `llp11` | LLP Form 11 | `llp8` | LLP Form 8 |
