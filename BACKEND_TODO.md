# ForgeX — Backend wiring TODO

The frontend for everything below is already built. This is the list of places
where the desktop shell is still a placeholder or waiting on the core /
controller side, plus the contract the UI expects.

Status: `[ ]` open · `[x]` done

---

## 0. Contract already wired (keep these signatures)

### Engine — called on the controller's worker thread

| Call | Returns | UI path |
| --- | --- | --- |
| `Engine.handler(query)` | `list[dict]` (search) or non-empty `dict` (owner/repo lookup) | list → `search_finished(list)`; dict → `repository_loaded(dict)` → Repository page; empty → `search_finished([])` |
| `Engine.popular_repositories()` | `list[dict]` | `home_actions("popular")` → `search_finished(list)` |
| `Engine.individual_repo_handler(repo)` | README markdown `str` (or `""`) | `load_repository(repo)` → `repository_readme_loaded(dict, str)`; empty → "No README found" |
| `Engine.last_error` | `str | None`, read right after each call | `error_occurred(str)` → themed error dialog |
| `Engine.fetcher.set_token(token / None)` | — | `login()` / `continue_anonymous()` |

Repo dict keys the UI reads: `name`, `full_name`, `description`, `stars`,
`forks`, `language`, `license`, `updated`.

### Controller signals the shell connects to (`ForgeXController`)

```
search_finished(list)
repository_loaded(dict)
repository_readme_loaded(dict, str)
error_occurred(str)
status_changed(str)
install_progress(int, str)
install_finished(bool, str)
```

Optional probes the shell already looks for (tasks 5 and 6):
`check_for_updates()` method and `update_checked(bool, str)` signal.

### UI shell (`MainWindow`)

- Nav rows: `0` Home, `1` Discover, `2` My Library, `3` Settings.
  **About was removed from the main nav** (it lives in Settings only).
  `Ctrl+1..4` follow the same order; `Ctrl+K` / `Ctrl+F` focus Discover search.
- Settings tabs (`settings_page.navigation` rows):
  `0` General · `1` Appearance · `2` Network · `3` Updates · `4` About.
- Local persisted state (QSettings `("Withering Studios", "ForgeX")`):
  `state/library.py` (`library/entries`), `state/search_history.py`
  (`search/recent`) — frontend only, no backend needed.
- Frontend motion (no backend): login + dashboard stagger entrance, page and
  settings-tab fades, dialog fade-in, status-label fade, results fade,
  animated install progress. The Settings → Appearance "motion" checkbox is
  **not yet connected** to these animations (see task 8).

---

## 1. Installation flow

- [ ] Implement `ForgeXController.install_repository(repo)` (currently `pass`).
- [ ] Emit `install_progress(percent, message)` while installing (0–100 + stage text).
- [ ] Emit `install_finished(success, message)` when done/failed.
- [ ] Add a cancel path — there is **no controller cancel API today**.

UI side (already built): `InstallPage`
(`ui/desktop/pages/install_page.py`) is connected in `MainWindow`:

- `backend.install_progress.connect(install_page.update_progress)`
- `backend.install_finished.connect(install_page.finish)`
- `install_page.cancel_requested.connect(MainWindow._cancel_install)`

`MainWindow._cancel_install()` currently only stops `backend._demo_install_timer`
if that attribute exists and calls `install_page.finish(False, ...)` locally —
it does not tell the backend. Suggested: add
`ForgeXController.cancel_install()` (and call it from `_cancel_install`; drop
the `_demo_install_timer` attr).

`InstallPage` API: `begin(repo)`, `update_progress(percent:int, message:str)`,
`append_log(text)`, `finish(success:bool, message:str)`.

## 2. "Installed" state in My Library / checklist

- [ ] Decide where installed packages live (registry / installed dir).
- [ ] Optional: emit a signal when an install actually succeeds, or an
      `installed_repos()` query so the UI can show real state.

Today `LibraryStore.record_installed(repo)` is called in
`MainWindow._start_install()` the moment the user clicks *Install repository*
— not on success. So the Home checklist step 4 ("Install a .forgeman package")
and the "Installed · …" activity entry mean "clicked install".

## 3. Home tile "Recently updated" (`ActionTile` 02, action `"recent"`)

- [ ] Add an engine query for recently-updated repos (e.g. `updated:>…` search)
      and hook it up to `ForgeXController.home_actions("recent")`.

`MainWindow._home_action("popular" | "recent")` now switches to Discover, shows
the loading skeleton (`SearchPage.begin_loading`) and calls
`backend.home_actions(action)`. `ForgeXController.home_actions` answers
non-`"popular"` actions with `search_finished([])` so the rail stops loading —
replace that early return with the real `"recent"` job (and emit
`search_finished(list)` as usual).

## 4. Repository page tabs: Files / Versions / Dependencies

- [ ] Expose repository file tree, latest releases and resolved dependencies
      to the controller.
- [ ] Add signals (e.g. `repository_files_loaded`, `repository_releases_loaded`,
      `repository_dependencies_loaded`) + `set_*` methods on the page.

Today only **README** is live in
`ui/desktop/pages/repository_page.py`. Tabs *Files*, *Versions*,
*Dependencies* are static `EmptyState` placeholders ("File tree on the way",
"No releases yet", "Nothing to resolve"). `Fetcher.fetch_latest_releases()`,
`fetch_asset_content()`, `Validator` and `Resolver` are unused by the UI so far.

## 5. Update check (Settings → Updates)

The UI is done: **"Check for updates"** button + status label
(`settings_page.check_updates_button`, `settings_page.update_status`).

- [ ] Add to `ForgeXController`:
      - method `check_for_updates(self)` → does the request off the UI thread
      - signal `update_checked = Signal(bool, str)` → `(available, message)`
- [ ] Optionally also respect the "auto update" checkbox (task 8) at startup.

`MainWindow` already wires it (no UI change needed):

- on click → `settings_page.update_check_requested` → `MainWindow._request_update_check()`:
  calls `backend.check_for_updates()` if it exists, otherwise waits 400 ms and
  shows *"Update checks aren’t connected to the backend yet."*
- at init → `backend.update_checked` (if the attribute exists) is connected to
  `settings_page.finish_update_check` — so the signal must be a class attribute
  on `ForgeXController` at window-construction time.

`SettingsPage` API: `update_check_requested` signal,
`begin_update_check()` (disables button, "Checking…"),
`finish_update_check(available: bool, message: str)`. Empty `message` falls
back to "A newer ForgeX is available." / "ForgeX is up to date.".
`settings_page.update_available` stores the last result.
Note: the "RELEASE CHANNEL" inset card text is still static placeholder copy.

## 6. Network settings (Settings → Network) — new UI, needs wiring

`ui/desktop/pages/settings_page.py`, tab index 2, is now three cards. Widgets
(live attributes on `SettingsPage`):

**GitHub connection**
- API endpoint: static label `https://api.github.com`
- `request_timeout` — `QComboBox`: index 0→10 s, 1→15 s (default), 2→30 s, 3→60 s

**Proxy**
- `proxy_enabled` — `QCheckBox` (toggles enabled state of the 5 fields below)
- `http_proxy` — `QLineEdit`, placeholder `http://127.0.0.1:8080`
- `https_proxy` — `QLineEdit`, placeholder `https://127.0.0.1:8443`
- `no_proxy` — `QLineEdit`, placeholder `localhost, 127.0.0.1, *.local`
- `proxy_username` — `QLineEdit`
- `proxy_password` — `QLineEdit` (password echo)
  Empty field = fall back to the system setting.

**TLS & certificates**
- `verify_ssl` — `QCheckBox`, default on
- `ca_bundle` — `QLineEdit` + BROWSE (`QFileDialog`, `*.pem *.crt`); empty = system trust store

Backend tasks:
- [ ] `Fetcher` must apply timeout, proxies and verification on every request.
      Today every call does `requests.get(url, headers=self.headers)` inline;
      `self.timeout = 15` is only passed in `fetch_top_repos`. Switching to a
      `requests.Session` (with `proxies=`, `verify=`, `timeout=`) would cover
      `search`, `fetch`, `fetch_readme`, `fetch_latest_releases`,
      `fetch_asset_content`. Also: 401/403 handling for proxy auth failures.
- [ ] Read the values from `SettingsPage` (e.g. `window.settings_page.*` or a
      `settings_changed` signal you add) and persist them (QSettings key like
      `network/...`).
- [ ] If the API endpoint should become configurable, turn the label into a
      field and thread it through `Fetcher`.

## 7. Settings — General / Appearance persistence

All UI-only today; nothing is stored or sent anywhere:
- `auto_update` (`QCheckBox`, "Check for updates when ForgeX starts"),
- `install_dir` (`QLineEdit`, default `~/ForgeX/Installs`, BROWSE → folder dialog),
- `theme` (`QComboBox`, one item: Cyber Sakura),
- `motion` (`QCheckBox`, "Enable subtle interface animations").

- [ ] Persist these (QSettings) and apply `install_dir` in the installer,
      `auto_update` at startup, `motion` to the `motion.py` helpers.
- [ ] `theme` is currently a single-option combo — add themes only when a
      second theme exists.

## 8. Login: remember session + token validation

- [ ] `remember` checkbox (`LoginPage.remember`, "Remember session on this
      device") is never read — `login(username, token)` always keeps the token
      session-only. Store/restore it if wanted (safe storage caveat).
- [ ] There is no login validation call: any non-empty username + token →
      `authenticated = True` → status "Connected to GitHub". A bad token only
      surfaces on the first search/fetch as the 401 error dialog. If you want
      an immediate check, add a controller method + use `status_changed` /
      `error_occurred` (or a new signal for `SettingsPage`-style feedback).

## 9. Small leftovers

- [ ] `MainWindow._cancel_install()` still references `backend._demo_install_timer`.
- [ ] `Fetcher.search()` / `fetch()` / `fetch_readme()` don't pass
      `timeout=` yet (single worker thread → a hung request stalls the queue).
- [ ] `README.md` "Current features" list can be updated once the above land.

---

## UI changes shipped in this round (reference)

- About removed from the main navigation (Home · Discover · My Library ·
  Settings); About page stays in Settings. Crumbs are 4 entries; `Ctrl+1..4`.
- Settings pane scrolls; Network tab = GitHub connection / Proxy / TLS cards;
  Updates tab has the Check-for-updates button + status line.
- Motion: login + dashboard staggered entrance, page and settings-tab fade,
  dialog fade-in, status pill label fade, results fade-in, install progress
  animates to each new value.
