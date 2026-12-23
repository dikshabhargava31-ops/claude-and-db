# Copy Tracker

Watches the Google Drive folder where scanned test copies are uploaded. It tells you when copies arrive, reminds you until they are checked and sent, and writes the report for management. It is free and runs inside your own Google account with Google Apps Script, not on GitHub: GitHub's timed runs start hours late, and this repository is public. It can only read Drive, never change it.

## What you get

- **Messages by email** (and an optional phone pop-up): copies uploaded, 6 hours left, deadline passed, all checked but not sent yet, and a 9 am summary while anything is pending. Nothing is sent between 10 pm and 7 am.
- **Dashboard:** every pending test with its deadline, how many copies are checked, who is missing, and a **Mark as sent to students** button.
- **Report for management:** today or the last 7 days. Edit the text, then email it, share it on WhatsApp or copy it.

## How the folders work

```
Test copies (the main folder)
└── 22 Dec Class 10 Science      one folder per test, test date in the name
    ├── asha.pdf                 scanned copies
    ├── bina.pdf
    └── Checked                  checked copies, with the student's name in the file name
        └── asha_checked.pdf
```

- A copy counts as checked when a file with the same name is in **Checked**. The student's name inside a longer one is enough: `Asha_Rao_ClassX_UT2_checked.pdf` matches `Asha Rao.pdf`, and one wrong letter is fine when it can't be another student. Moving the file there works too. If the names are too different, press **All are checked**.
- The folder can also be called *Checked Copies*. A file with `checked` in its own name counts as checked even without that folder.
- The deadline is 24 hours after 6 pm on the test date in the folder's name. If the name has several dates, such as `(7,11,12 Dec)`, the last one before the upload counts. Without a date (or with a date more than 14 days before the upload), it is 24 hours after the upload.
- Drive can't show that a copy reached a student, so *sent* is the one thing you mark yourself, with one click per test.
- When copies reach Drive after the deadline, reminders and the report say so.
- Files named like *Question paper*, *Test paper*, *Answer key*, *Solution*, *Marks summary* or *Score sheet* are ignored, and so are the folders *Teachers Checked copies* and *Result Analysis* (`IGNORE_FOLDERS` in the settings).
- Copies uploaded more than 2 days before setup are ignored.

## Setup (once, about 10 minutes, on a laptop)

Use the Google account that can open the copies folder.

1. Open [script.google.com](https://script.google.com), choose **New project** and name it `Copy Tracker`.
2. Click the gear (**Project Settings**) and tick **Show "appsscript.json" manifest file in editor**. Go back to the **Editor**.
3. Replace everything in `appsscript.json` with [appsscript.json](appsscript.json), and everything in `Code.gs` with [Code.gs](Code.gs).
4. Click **+** next to Files, choose **HTML**, name it `Dashboard`, and replace its contents with [Dashboard.html](Dashboard.html).
5. At the top of `Code.gs`, paste the main folder's link into `FOLDER` and management's email into `MANAGEMENT_EMAILS`. Save all files.
6. Choose **setup** next to *Run* and click **Run**. Google asks for permission. It warns that the app isn't verified, because you made it yourself: click **Advanced → Go to Copy Tracker**, then **Allow**. An email saying *Copy Tracker is on* arrives.
7. Click **Deploy → New deployment → Web app**, keep *Execute as: Me* and *Who has access: Only myself*, and click **Deploy**. Open the web app link and bookmark it on your laptop and phone. After you open it once, every reminder carries the link.

**Phone pop-ups (optional):** install the free **ntfy** app, subscribe to a topic name nobody could guess, and put that name in `NTFY_TOPIC`. Pop-ups carry folder names and counts, never students' names.

## Changing it later

Settings at the top of `Code.gs` apply to reminders as soon as you save. For the dashboard, also click **Deploy → Manage deployments → Edit → New version**. If the dashboard shows a Drive error on a phone signed in to several Google accounts, open it in a browser signed in to only this one.

`node copies/test.js` tests the rules against a pretend Drive.
