<!-- prashant-ascii.svg and info-card.svg are generated locally (scripts/make_ascii_svg.py,
     scripts/make_info_card.py). contrib-heatmap.svg is refreshed daily by
     .github/workflows/update-profile-art.yml from public contribution data. -->
<div align="center">

<code>prashant@github ~ $ ./contributions.sh</code>

<img src="./contrib-heatmap.svg" width="860" alt="Prashant's GitHub contribution graph, refreshed daily" />

<code>prashant@github ~ $ whoami</code>

<table>
  <tr>
    <td valign="top"><img src="./prashant-ascii.svg" width="370" alt="ASCII-art portrait of Prashant Tilwani" /></td>
    <td valign="top"><img src="./info-card.svg" width="490" alt="Prashant Tilwani: AI Automation Expert and Full-Stack Software Developer at Autoanyio. Stack: n8n, Cursor, Antigravity, Claude Code, ElevenLabs, Supabase, Airtable, Python, JS." /></td>
  </tr>
</table>

<br>

<code>prashant@github ~ $ ./yext-workflow.sh</code>

<img src="https://github.com/user-attachments/assets/222d8a3f-f65b-425b-b01d-92929c48df23" width="860" alt="Yext Workflow Automation — sheet row in, scheduled post out. Created by Autoany." />

<p>
  <sub>Fairplay Yext · n8n · Google Sheets → Drive → Cloudinary → Yext → Google &amp; Facebook</sub><br>
  <b>Want this workflow?</b> Contact <b>Autoany</b> · created by Autoany
</p>

</div>

<details>
<summary><b>See Complete Details</b> — video + project breakdown</summary>
<br>

https://github.com/user-attachments/assets/f4dad484-0364-4971-b32c-53a71a92994c

#### Yext Post Scheduling (n8n)

Two n8n workflows turn **one Google Sheet row** into a scheduled **Google Business Profile + Facebook** post in Yext.

**Pipeline**

`Google Sheets → n8n → Google Drive → Cloudinary → Yext → Google & Facebook`

**What it does**

1. Reads the planning sheet (`Casino`, `Actie`, `Datum`) and parses Dutch date phrases (`elke vrijdag`, `okt`, `VR 12 JUNI | 21:00-01:00`)
2. Finds the promo photo in Drive across filename variants (`80s` / `80` / `80's` × `.png/.jpg/.jpeg`)
3. Uploads to Cloudinary, probes the top band for contrast, and stamps the date as a banner
4. Writes the finished row to the final sheet (`status: klaar`), then POSTs each network to the Yext Posts API with `postDate` set to **19:00 Amsterdam, two days before** the event — no cron; Yext holds the schedule

**Built for** ops and marketing teams that plan casino promos in a spreadsheet.

**Punchline:** sheet row in → scheduled post out.

**Want this workflow?** Contact **Autoany** · [hello@autoany.io](mailto:hello@autoany.io)

</details>

