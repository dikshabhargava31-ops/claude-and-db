# Copy Tracker

A dashboard for the scanned test copies in Google Drive, built like the Instagram Planner: https://dikshabhargava31-ops.github.io/claude-and-db/copies/

- **To do:** four numbers at the top (tests to finish, late, copies to check, ready to send); click one to see only those. Each test shows what is left, when it is due and whose copies are missing. **Mark as sent** appears once every copy is checked; the rest is under **More**, including *Already sent to students* for work finished before you started tracking.
- **Calendar:** each test on the day it is due. **Sent:** finished tests, on time or late.
- **Report:** today or the last 7 days, for management. Edit it, then share it on WhatsApp, open it in Gmail or copy it.
- **Reminders** (email and laptop pop-up, 9 am to 9 pm), in case you forget to open the page: when copies are uploaded and you haven't opened the page since, 6 hours before a deadline, and once a day while a test is late. Turn them off at the bottom of the page. They name test folders, never students.

## How the folders work

```
Test copies (the main folder)
└── 22 Dec Class 10 Science      one folder per test, test date in the name
    ├── asha.pdf                 scanned copies
    ├── bina.pdf
    └── Checked                  checked copies, with the student's name in the file name
        └── asha_checked.pdf
```

- A copy counts as checked when a file with the same name is in **Checked**. The student's name inside a longer one is enough: `Asha_Rao_ClassX_UT2_checked.pdf` matches `Asha Rao.pdf`, and one wrong letter is fine when it can't be another student. Moving the file there works too. If the names are too different, choose **More → All are checked**.
- The folder can also be called *Checked Copies*. A file with `checked` in its own name counts as checked even without that folder.
- The deadline is 24 hours after 6 pm on the test date in the folder's name. If the name has several dates, such as `(7,11,12 Dec)`, the last one before the upload counts. Without a date (or with a date more than 14 days before the upload), it is 24 hours after the upload.
- Drive can't show that a copy reached a student, so *sent* is the one thing you mark yourself, with one click per test.
- When copies reach Drive after the deadline, the report says so.
- Files named like *Question paper*, *Test paper*, *Answer key*, *Solution*, *Marks summary* or *Score sheet* are ignored, and so are the folders *Teachers Checked copies* and *Result Analysis* (`IGNORE_FOLDERS` in `core.js`).
- Tests whose copies were all uploaded more than 2 days before you chose the folder are left out. One newer copy brings in the whole test. To see older tests, change **Show copies uploaded from** on the To do page.
- Scans may also sit in a folder named *Unchecked Scanned Copies* inside the test's folder.

## Setup (once)

1. Open the page. It uses the Instagram Planner's sign-in; in a new browser, paste a [GitHub token](https://github.com/settings/tokens/new?scopes=repo&description=Copy%20Tracker) with `repo` ticked.
2. Paste the link of the main Drive folder and click **Start tracking**.
3. For an icon on the laptop: in Chrome, menu (⋮) → **Cast, save and share → Create shortcut**.

The robot Google account from the Instagram Drive inbox reads the folder (view only). A folder that anyone with the link can open needs nothing more. If the folder is restricted, share it with the robot's email address as a **Viewer**; the page shows the address when it can't get in.

## How it works

- The *Copy Tracker* workflow (`.github/workflows/copies.yml`) runs `run.js`, which reads Drive every 15 minutes from about 5 am to 9 pm, India time. GitHub sometimes starts the first run of the day late. Opening the page checks Drive too, and so does **Check Drive now**.
- Data stays in `copies/` in the private `instagram-schedule` repository, because it has students' names: `scan.json` (what Drive holds) and `marks.json` (what you marked, the folder). This repository is public, so run logs show counts only.
- It uses the existing secrets: `GOOGLE_SERVICE_ACCOUNT` and `SCHEDULE_REPO_TOKEN` (Instagram scheduler), `GMAIL_ADDRESS`, `GMAIL_APP_PASSWORD` and `NTFY_TOPIC` (daily assistant, `assistant/README.md`). To send a test reminder, run the workflow with mode *test*.
- The rules and settings (deadline hours, reminder times, ignored files) are in `core.js`. `node copies/test.js` tests them against a pretend Drive.
