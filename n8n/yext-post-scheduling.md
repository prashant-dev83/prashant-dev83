# Yext Post Scheduling · n8n

**Category:** n8n · **Built by:** [Autoany](mailto:hello@autoany.io) · **Profile:** [prashant-dev83](https://github.com/prashant-dev83)

Two n8n workflows turn **one Google Sheet row** into a scheduled **Google Business Profile + Facebook** post in Yext.

**Punchline:** sheet row in → scheduled post out.

---

## Project video

https://github.com/user-attachments/assets/f4dad484-0364-4971-b32c-53a71a92994c

---

## Pipeline

`Google Sheets → n8n → Google Drive → Cloudinary → Yext → Google & Facebook`

---

## What it does

1. Reads the planning sheet (`Casino`, `Actie`, `Datum`) and parses Dutch date phrases (`elke vrijdag`, `okt`, `VR 12 JUNI | 21:00-01:00`)
2. Finds the promo photo in Drive across filename variants (`80s` / `80` / `80's` × `.png/.jpg/.jpeg`)
3. Uploads to Cloudinary, probes the top band for contrast, and stamps the date as a banner
4. Writes the finished row to the final sheet (`status: klaar`), then POSTs each network to the Yext Posts API with `postDate` set to **19:00 Amsterdam, two days before** the event — no cron; Yext holds the schedule

---

## Why it matters

Built for ops and marketing teams that already plan casino promos in a spreadsheet. It understands how the team actually writes dates — not a sanitized date-picker fantasy.

---

## Want this workflow?

Contact **Autoany** · [hello@autoany.io](mailto:hello@autoany.io)

← [Back to profile](https://github.com/prashant-dev83)
