---
name: play-first-release
description: "Automate the first manual Google Play Console release of a paid Android app (app creation, App content declarations, IARC, Data safety, listing with translation, VAT-correct price, countries, production release, Send for review) via Peter's logged-in Chromium over CDP. Use to publish, submit or set up a new app in the Play Console."
---

# Play Console first release

Google allows the first upload of every app only through the Play Console UI (the Publishing API works from the second release on; kit `docs/play-release-automation.md`). This skill scripts that UI. Proven on ten apps on 2026-11-19 (In Memoriam Pascal, Buchstabenfährte, Themetrail and Taktfunke fully unattended).

## Authorisation and stops
- Peter's go of 2026-11-19 covers: accept Play App Signing (Google-generated key, the default), fill and submit the declarations from the app's `play/DECLARATIONS.md`, set the price from the price list, release straight to production and send for review without internal testing. Ask before applying it to apps outside the current wave.
- Stop and ask on: a declaration the DECLARATIONS file does not answer, a rating above the declared audience (never weaken a true answer), a missing price, a hash mismatch, a consent not listed above, any billable action.
- Logins are Peter's. Never type credentials.

## Setup (once per session)
1. Private config `~/sync/ai/play-console/config.env` (account ID, contact email, website, CDP URL, browser profile). Never copy it or the app specs into a public repo.
2. Start a visible Chromium with its own profile and a loopback-only debug port, then ask Peter to log in to Play Console in that window:
   `setsid nohup chromium --user-data-dir=$HOME/.local/share/play-console-chromium --remote-debugging-address=127.0.0.1 --remote-debugging-port=9333 --no-first-run https://play.google.com/console >/dev/null 2>&1 &`
   The Playwright MCP is headless with a throwaway profile and cannot be used for this. Close Chromium when the wave is done (the port gives any local process the Google session).
   - **schulpc (browser host since 2026-12-22, signed in; console only since 2026-12-23, no desktop):** start it on a virtual X screen: `setsid nohup xvfb-run -a -s '-screen 0 1600x1000x24 -nolisten tcp' chromium --ozone-platform=x11 --password-store=basic --user-data-dir=$HOME/.local/share/play-console-chromium --remote-debugging-address=127.0.0.1 --remote-debugging-port=9333 --no-first-run https://play.google.com/console >/dev/null 2>&1 < /dev/null &` and drive it over CDP (verified signed in 2026-12-23 with `session-cdp.mjs check`). Always pass `--password-store=basic`: the session was imported with it, and any other key store makes Chromium delete the cookies it cannot decrypt. A new Google login needs Peter at the screen: `sudo systemctl start display-manager` gives the Plasma password prompt on tty1 (Wayland command: `WAYLAND_DISPLAY=wayland-1 XDG_RUNTIME_DIR=/run/user/1000 ... --ozone-platform=wayland`), stop it afterwards. Close Chromium with CDP `Browser.close` (`CLOSE=1 node scripts/session-cdp.mjs check 9333 <url>`), not `pkill`, or new cookies are lost.
   - **xps13 (standby copy):** the original profile still works there with only `WAYLAND_DISPLAY=wayland-1 XDG_RUNTIME_DIR=/run/user/1000` exported (Secret Service key). Never set `XDG_CURRENT_DESKTOP=KDE`: Chromium then switches to KWallet and deletes every cookie.
   - **Moving the session to another host:** `scripts/session-cdp.mjs export <port> <file>` on the old host (profile started as above), copy the profile without `Cache`, `Code Cache`, `GPUCache`, `Singleton*` and `Default/Cookies*`, then on the new host `session-cdp.mjs import <port> <file>` (closes Chromium cleanly) and `session-cdp.mjs check <port> https://play.google.com/console`. The file holds the Google session: mode 600, delete it on both hosts right after.
3. Verify the bundle: `cd ~/sync/play-releases/<app> && sha256sum -c SHA256SUMS`, and compare the AAB hash with the table in the first-release notes.

## App spec
One file per app in `~/sync/ai/play-console/apps/<code>.env` (see the existing ones): `CODE NAME PACKAGE TYPE(App|Game) LANG_LABEL L2_LABEL META LOCALES CATEGORY PRICE(gross EUR) UK(yes|no) AGES("13-15|16-17|18 and over") TEACHER(yes|no) PRIVACY TERMS IARC_CAT("Game"|"All Other App Types") IARC_OVERRIDES(lines "<question regex>=<answer>") AAB VC`. Values come from the first-release notes (Part C) and the app's `play/DECLARATIONS.md`, `play/PUBLISHING.md`.

## Run
`scripts/first-release.sh <spec> [step ...]` from the working directory (state and asset copies go to `.scratch/play-console/`, the app URL to `<code>.url`). Steps in order: `create content rating audience safety settings listing price countries release check submit`. Every step stops with `STOP:` on anything unexpected; fix it, then rerun from that step.
- Apps whose questionnaire has any "Yes" answer: first `DRY=1 first-release.sh <spec> rating`. A Yes opens follow-up checkboxes that `q.mjs` does not list (for alcohol: "Alcohol", then "Reference / Use / Encourages", then a "Rarely / Often" radio). Read the whole form with `node scripts/pw.mjs snap`, tick with `node scripts/pw.mjs force 'role=checkbox[name="Reference"]'`, answer the rest with `node scripts/allno.mjs`, check `node scripts/q.mjs list` against DECLARATIONS.md, then Save, Next, read the ratings, Save, and continue with the steps after `rating`. LinguaFusion (alcohol reference, rarely) came out PEGI 3. Some groups ignore every Playwright click; `scripts/nat.sh <group index> <label>` clicks the native input instead. Unlabelled follow-up checkboxes ("Violence or implied violence against humans") need `pw.mjs force '[role=tabpanel] input[type=checkbox] >> nth=<i>'`. The Knots of Alderwick (text-only historical violence referred to, realistic, no gore, alcohol reference) came out PEGI 3, USK 6, ESRB E10+.
- If `release` stops after the upload, the bundle sits on the open, unsaved draft page: fill name and notes and Save there by hand instead of rerunning (a second upload of the same versionCode fails).
- One app at a time. Do not click in the same app in another browser while a step runs.

## Gotchas learned (2026-11-19)
- **Price is net of VAT.** "New price in EUR" excludes VAT; 2.99 became EUR 3.59 in Austria. The script enters P/1.20 for all countries, then P/(1+rate) per euro country until every EEA euro country shows P; non-euro EEA countries keep Play's rounded conversion.
- **Listing save:** "Change saved" does not always complete the dashboard task. The `check` step catches it; Peter fixed Sudoku Grove with one more manual Save in the listing editor.
- **Asset order:** adding several screenshots in one panel action shuffles them, so the script adds one file per action. Copies get unique names (`<code>-<lang>-<slot>-<n>.png`) because the asset library is shared by all apps.
- **Translation graphics:** a translation inherits the default language's graphics; the script replaces icon, feature graphic and screenshots only where the files differ.
- **Country checkboxes:** a click sometimes does not register (Germany twice); the script re-checks every country and the targeted count.
- **IARC:** questions appear progressively and some groups ignore the first click; the script loops until every question has an answer. "Reference, News, or Educational" no longer exists: education apps use "All Other App Types" plus "primarily a news or educational product = Yes"; games use "Game".
- **AI asset declaration:** "Don't label assets" is correct for the kit apps (graphics rendered by repo scripts, screenshots from the app). Check this for other apps.
- **Target audience under 13** adds the Families certification, the Teacher Approved choice and the Families badge in Data safety; 13+ apps go straight to the summary.
- Managed publishing is off, so an approved app goes live automatically. The deobfuscation-file warning on release is harmless (no R8 mapping).

## Gotchas learned (2026-12-14, Handduett)
- **Wayland desktop (xps13):** the start command fails with "Missing X server"; add `--ozone-platform=wayland` and export `WAYLAND_DISPLAY=wayland-1 XDG_RUNTIME_DIR=/run/user/1000` when starting it over SSH.
- **Target audience "I certify" checkbox:** a JS click (the `clicksel` fallback) ticks the hidden input without updating the form; Next then does nothing, with no request and no error. The script now clicks the label with the real mouse (`pw.mjs mouseat`). If the wizard is already stuck, reload the page (unsaved answers reset) and rerun the step.
- **Asset library (2026-12):** the slot button is "Open asset library" (was "Add assets"); in a translation there is no "Remove <file>" button, an upload into a one-asset slot (icon, feature graphic) replaces the inherited graphic at once. The script handles both. If a run dies mid-listing, nothing is saved: rerun the step.
- **SSH to xps13 drops long commands** (Cloudflare tunnel): run steps with `setsid nohup … > log &` on the browser host and follow the log.
- **Feedback survey:** a "Please help us improve Play Console" card in an `about:blank` frame can cover the bottom right corner; close it in its frame (`frame.getByText('No thanks')`).

## Gotchas learned (2026-12-22, Kaufstunde)
- **IARC draft:** `DRY=1 … rating` leaves a saved draft; the overview then shows "Start new questionnaire" disabled plus a plain "Edit" button, which the rating step now clicks. "All Other App Types" asked 9 questions (all No for a calculator): PEGI 3, USK all ages, ESRB Everyone.
- **Service account:** a new app answers `npm run play -- status` with HTTP 403 until `play-publisher` gets the app's permissions in Users and permissions (Handduett E2). That invite is Peter's (kit `docs/play-release-automation.md`); ask before doing it. With his go: Users and permissions > play-publisher > Manage > App permissions > Add app > tick the app > Apply; in the dialog "View app information" is pre-ticked, tick "Release to production…", "Release apps to testing tracks" and "Manage store presence" (Play then locks in "Manage policy declarations" and "Manage deep links", 7 in total like every other app) > Apply > Save changes > Yes. The app table pages at 10 rows, so newer apps sit on page 2. Kaufstunde 2026-12-22.
- After "Send changes for review" the publishing page runs "quick checks" for up to 12 minutes; the production track already says "Release 1.0.0 in review".
- An existing profile kept the Play Console session for days: check `pw.mjs url` before asking Peter to log in.

## After submitting
Tick the app in the first-release checklist (full app names, not short codes), record anything new under Gotchas here, and note the state in the kit's `.agents/session-handoff.md`.
