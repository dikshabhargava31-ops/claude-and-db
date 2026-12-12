# Instagram scheduler

This tool posts to any number of Instagram accounts on a schedule, for free. You list your posts in `posts.csv`. Every 15 minutes, GitHub Actions publishes the ones that are due through Instagram's official API, then records them in `published.json` so nothing is posted twice.

- **Post types:** single photos, carousels (2–20 photos or videos), Reels and Stories, each with an optional first comment.
- **Timing:** GitHub often starts scheduled runs hours late, so a run doesn't just post what's due. While a post is coming up in the next 5½ hours, the run stays open, re-reads the schedule every 2 minutes and publishes each post on time. When its 5½ hours are up and another post is due within a day, it starts the next run itself, because GitHub has gone more than 7 hours without starting a scheduled run. The planner also starts a run whenever you save a post. Waiting uses free Actions minutes, because this repository is public.
- **Safety:** a post that fails is retried in each of the next 2 runs, then left alone. A post more than 12 hours late is skipped, so an old date typed by mistake never posts.

## 1. Set up each Instagram account (once)

1. **Make the account professional.** In the Instagram app, go to Settings → *Account type and tools* → *Switch to professional account* (Business or Creator). This is free and doesn't need a Facebook Page.
2. **Create one Meta app for all accounts.** On [developers.facebook.com](https://developers.facebook.com/apps), choose *Create app* and pick the use case *Manage messaging & content on Instagram*. Leave the app in development mode; it works for your own accounts without App Review.
3. **Add each account as a tester.** In the app, open *App roles → Roles → Add people → Instagram Tester* and enter the username. Then accept the invite on Instagram: Settings → *Website permissions → Apps and websites → Tester invites*.
4. **Get each account's ID and token.** In the app, open *Instagram → API setup with Instagram business login → Generate access tokens* and click *Add account*. Log in to that account and allow the permissions for content publishing and comments. Copy the **Instagram user ID** (the number) and the **token**. Each token lasts 60 days; step 3 renews it automatically.

## 2. Add the accounts to GitHub (once)

In this repository, open Settings → *Secrets and variables → Actions → New repository secret*. Name it `IG_ACCOUNTS` and paste one entry per account. You choose the short names (like `ipa`); they're what you type in `posts.csv`:

```json
{
  "ipa": {"user_id": "17841400000000000", "token": "IGAA..."},
  "second": {"user_id": "17841400000000001", "token": "IGAA..."}
}
```

### Adding another account later

You don't need to touch `IG_ACCOUNTS`, whose tokens have been renewed since you pasted them.

1. **Connect it in Meta.** Do steps 1.1, 1.3 and 1.4 for the new account in the same Meta app: make it professional, add it as an Instagram Tester and accept the invite, then copy its user ID and token.
2. **Give it its own secret.** Create a repository secret in the first free slot, from `IG_ACCOUNT_1` to `IG_ACCOUNT_10`. As its value, paste a short name (lowercase letters, digits or `_`), the user ID and the token, separated by spaces: `school 17841400000000003 IGAA...`.
3. **Show it in the planner.** Add the short name and the Instagram username to `instagram/accounts.json` in the private `instagram-schedule` repository (`"school": "school_username"`).

Run *Instagram scheduler* with mode *verify* to check it. The weekly renewal covers these secrets too. For more than 12 accounts in all, add `IG_ACCOUNT_11` and up to the `env` lists in both `instagram-*.yml` workflows.

## 3. Let tokens renew themselves (once)

Tokens expire after 60 days. The *Instagram token refresh* workflow renews them every Monday, but it needs permission to save the new tokens:

1. Create a [fine-grained token](https://github.com/settings/personal-access-tokens/new). Give it access to this repository only, with **Secrets: Read and write**.
2. Save it as a repository secret named `GH_PAT`.

If a token expires anyway, generate a new one (step 1.4) and update `IG_ACCOUNTS`.

## 4. Schedule posts

The easiest way is the **Instagram Planner**: https://dikshabhargava31-ops.github.io/claude-and-db/schedule/

- **Calendar:** month, week and list views of every post, colour-coded by account and status. Filter by account, and click a post to see its preview, edit it, duplicate it, delete it or post it now. Posts that failed are flagged at the top with Instagram's reason.
- **Create post:** pick one or more accounts. Drop in JPG, PNG or MP4 files; PNGs become JPGs and large photos are scaled to 1440 px. The type (photo, carousel, reel or story) follows from the files, and you can change it. A live Instagram-style preview sits beside the form. Instagram's limits (photo shape, reel length, caption length, 30 hashtags) are checked before anything is saved.
- **Files:** the page uploads them to the public repository [`instagram-media`](https://github.com/dikshabhargava31-ops/instagram-media), because Instagram only downloads media from a public link. Large media never goes into this repository.
- **Publish due now:** publishes anything already due straight away.
- **Signing in:** the page uses a [classic token](https://github.com/settings/tokens/new?scopes=repo&description=Instagram%20Planner) with the `repo` box ticked, which also opens the private `instagram-schedule` repository. It's kept only in that browser. If you're already signed in to the IPA Priority Board in the same browser, the page reuses that sign-in.
- **Accounts:** the account list comes from `accounts.json` (short name → Instagram username, no tokens). When you add an account to `IG_ACCOUNTS`, add it there too.

For files made in a Claude Code session, `prepare_media.py` does the same conversion and checks, then copies the files into a clone of `instagram-media`. `CLAUDE.md` has the steps.

You can also add rows to `posts.csv` by hand, on github.com or in Excel or Google Sheets (save as CSV):

| Column | What to put |
| --- | --- |
| `id` | Any unique name, like `diwali-offer`. Start it with `#` to switch the row off. |
| `account` | A short name from `IG_ACCOUNTS`. |
| `publish_at` | India time, like `2026-11-01 18:30`. Add an offset (`2026-11-01T18:30+04:00`) to use another zone. |
| `type` | `post`, `carousel`, `reel` or `story`. |
| `media` | A public `https://` link to the file. For a carousel, put the links in order separated by `\|`. |
| `caption` | The caption, up to 2,200 characters. Wrap it in quotes if it has commas or line breaks. |
| `first_comment` | Optional, for example the hashtags. |
| `collaborators` | Optional. Up to 3 Instagram usernames, separated by spaces (`@` optional). They get a Collab invite; once they accept, the post shows on their profile too. Photos, carousels and reels. |
| `user_tags` | Optional. Up to 20 usernames to tag: on the photo, the reel, or a carousel's first photo. If Instagram refuses a collaborator or tag (a private or misspelled account), the post still goes out on time without them and the planner shows why. |

### Media files

Instagram downloads each file from its link, so the link has to open the file itself, not a preview page. The planner and `prepare_media.py` handle this by putting files in `instagram-media`. If you add a link by hand, note that Google Drive and Dropbox share links don't work.

- **Images:** JPEG only. Use a 4:5 ratio (1080×1350) for the feed and 9:16 (1080×1920) for Stories.
- **Reels:** MP4 or MOV, 9:16, 3 seconds to 15 minutes, up to 300 MB. Videos rendered in `videos/<name>/renders/` are already the right size.
- **Export settings:** [EXPORT-GUIDE.md](EXPORT-GUIDE.md) has the settings to give whoever edits the reels. The planner shows a yellow warning when a dropped video has the audio fault below.
- **Audio check:** before posting any video, the scheduler checks the audio's timestamps. Some exports (all the CUET reels so far) label about 2.3 s of audio frames near the start with almost the same time and then jump ahead. Players play the frames in order and sound fine, but Instagram follows the timestamps, so that stretch came out garbled, then silent. The scheduler rebuilds the timestamps in playing order (the video stream is copied unchanged) and posts the repaired copy through the temporary release. Videos posted from the Instagram app don't have the problem because the app re-encodes them.
- **Big videos:** the planner uploads any video over 20 MB as 20 MB pieces plus a `.parts.json` file that lists them, retrying a piece if GitHub times out checking it. GitHub refuses files over 100 MB, and its secret-scanning check can time out on big single files ("Repository rule violations found: Timed out validating the rule"). `prepare_media.py` pushes with git and splits only files over 95 MB. At posting time the scheduler joins the pieces and puts the video in this repository's temporary `instagram-upload` release, Instagram downloads it from there, and the scheduler deletes it two days later. Instagram goes back to the file while publishing; deleting it straight away left reels with garbled, then silent audio in their first seconds. Reels can be up to 300 MB; stories and carousel videos up to 100 MB.
- **Daily limit:** each account can publish a limited number of posts per day through the API (100 at the time of writing). The *verify* run shows the current limit.

## Reels from Google Drive

Instead of downloading reels from WhatsApp, the editor puts finished reels in a Google Drive folder. Every hour the *Instagram Drive inbox* workflow lists that folder in `drive.json`. The planner then shows a blue banner ("3 reels in Google Drive aren't scheduled yet") and a **Drive** tab with each video's status: *Not scheduled*, *Scheduled* or *Posted*. **Schedule** opens Create post with the video and its account already chosen; there is nothing to download or upload. At posting time the scheduler downloads the video from Drive, repairs its audio if needed, and hands Instagram a temporary link to it, so reels up to Instagram's 300 MB limit work.

**The folder:** one folder (for example *To post*) with one subfolder per account, named after the account's short name in `accounts.json` (`cuet`, `ipa`, `parthu`, `ipaca`, `theopsroom`, `ipainstitute910`, `ipainstituteiitjee`, `ipainstituteneet`) or its Instagram username; capitals, spaces, dots and underscores don't matter (`everything_cuet` and `ipa institute 9_10` work). Only MP4 and MOV videos count. The planner flags a subfolder that matches no account. A video stays listed until it is moved out of the folder; posted ones are hidden unless you click *Show posted*. For a reel you won't post through the scheduler (for example one posted from the Instagram app), click **Don't post** and pick a reason, with an optional note: it leaves *Not scheduled yet* and the banner, and shows under *Show not posting* with the reason, where **Undo** brings it back. These choices are saved in `drive-skipped.json` in `instagram-schedule`. Create post and a post's details also show Google's Drive player under the preview, for whoever is signed in to Google in that browser with access to the folder.

### Connect Drive (once)

1. **Create a robot Google account (a service account).** In [Google Cloud console](https://console.cloud.google.com/), create a project (any name). Open *APIs & Services → Library*, search for **Google Drive API** and click **Enable**. Then open *IAM & Admin → Service Accounts → Create service account*, name it `instagram-scheduler` and click **Done** (it needs no roles). Open it, go to **Keys → Add key → Create new key → JSON**: a `.json` key file downloads. Copy the service account's email address (it ends in `iam.gserviceaccount.com`).
2. **Share the folder with it.** In Google Drive, create the *To post* folder and its subfolders, then **Share** the *To post* folder with that email address as a **Viewer**. It can see only what is shared with it.
3. **Add two repository secrets** (Settings → Secrets and variables → Actions → New repository secret):
   - `GOOGLE_SERVICE_ACCOUNT`: open the `.json` key file in a text editor and paste all of it.
   - `DRIVE_FOLDER_ID`: the folder's id, the part after `/folders/` in the *To post* folder's link (`https://drive.google.com/drive/folders/THIS_PART`).
4. **Check it.** Run *Actions → Instagram Drive inbox → Run workflow*, or click **Check Drive now** in the planner's Drive tab. The run's log lists every video it found and any subfolder it skipped.

Delete the key file from your computer once it's saved in GitHub. `drive.json` (file names and Drive ids) is kept in the private `instagram-schedule` repository with the rest of the schedule.

In `posts.csv` a Drive video's `media` is `drive://<file id>/<name>.mp4`. Only reels, stories and carousel videos can come from Drive; photos still go through the planner's upload.

## Check and run

- **Check the list:** the *Actions* tab shows every run and what it posted or why it failed. On your own computer, with `instagram-schedule` cloned next to this repository, `IG_DATA_DIR=../instagram-schedule/instagram python3 instagram/ig_scheduler.py check` validates `posts.csv` and lists what is queued.
- **Run it now:** go to *Actions → Instagram scheduler → Run workflow*. Choose *dry-run* to only see what would be posted, *verify* to check that every account's token works, *probe* with a link to have Instagram fetch and process that file, or *media-url* with an account and media id (`cuet 1790…`) to download the copy Instagram serves for a published post and compare it with the original. These never publish anything.
- **Retry a failed post:** in the planner, open it and click *Post now* (it gets a fresh set of tries), or *Edit* it. By hand: fix it in `posts.csv`, delete its entry under `"failed"` in `published.json`, and give it a new `publish_at` if it is more than 12 hours late.

## Good to know

- **The schedule is private.** `posts.csv`, `published.json`, `accounts.json` and `drive.json` live in the private repository [`instagram-schedule`](https://github.com/dikshabhargava31-ops/instagram-schedule), under `instagram/`. This repository keeps only the code and workflows, so it stays public and its Actions minutes stay free. The workflows check the schedule out with the `SCHEDULE_REPO_TOKEN` secret (a fine-grained token with *Contents: Read and write* on `instagram-schedule` only). Posts and captions from before 7 December 2026 remain in this repository's history.
- **Scheduled runs can switch off.** GitHub turns off scheduled workflows in a public repository after 60 days without commits. Each published post makes a commit. If nothing is posted for two months, re-enable the workflow from the Actions tab.
