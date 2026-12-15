# When a Hive update does not finish

<!-- Generated from content/update-help.json by build.py; edit that file instead. -->

Go through the steps in order and stop as soon as `hive update` finishes. Your settings, knowledge and projects stay as they are. Reinstalling comes last.

Web page (English, 한국어, 日本語): https://aigent-hive-website.vercel.app/update/

Every step keeps the user's settings, knowledge and projects. Reinstalling comes last.
Run only the commands that match the actual installation (step 1 and step 2).

<a id="check-version"></a>

## 1. Check which `hive` runs and its version

Open a new terminal window. These show the version and where the `hive` you actually run lives.

If the version is already the newest but the update printed an error or an unfinished notice, keep going. The program is updated; only your user settings are left.

Any system:

```sh
hive --version
```

Windows:

```sh
where.exe hive
```

macOS · Linux:

```sh
which -a hive
```

<a id="install-method"></a>

## 2. Find out how Hive was installed

If the path from step 1 contains `node_modules`, npm installed Hive. Otherwise the install script did: its folder has `share/aigent-hive/install-receipt.json` (Windows: `%LOCALAPPDATA%\AigentHive`, macOS and Linux: `~/.local`).

If step 1 lists more than one `hive`, the first one runs. Fix that one and leave the others alone until the end.

Any system:

```sh
npm ls -g aigent-hive
```

<a id="unfinished"></a>

## 3. The update stopped before it finished

The new program is installed, but your user settings were not updated yet. Usually an older Hive stopped waiting, or a setup question needed a person.

Run the update again in your own terminal, not from inside an AI app, so Hive can ask its questions. If it says setup is pending, continue the setup.

Any system:

```sh
hive update
```

Any system:

```sh
hive setup --scope user --resume
```

<a id="settings-missing"></a>

## 4. Hive has no saved settings yet

This computer has the program but no Hive user settings. Run the setup once in a terminal; it asks a few questions.

Any system:

```sh
hive setup --scope user
```

<a id="conflict"></a>

## 5. Saved settings or progress differ from what Hive expected

Hive changed nothing it was unsure about. Check the saved progress, then run the update again.

Do not delete files in `~/.hive` by hand; that can lose settings Hive could still keep.

Any system:

```sh
hive setup --progress status --scope user
```

Any system:

```sh
hive update
```

<a id="verification"></a>

## 6. Hive could not confirm the result

Some steps may already be done. Run the check, then the update again: a second run finishes only what is left.

Any system:

```sh
hive doctor
```

Any system:

```sh
hive update
```

<a id="close-apps"></a>

## 7. An app is holding Hive files open

Close Claude, Codex and Antigravity completely (every window), then run the update again.

On Windows, a still-running older `hive.exe` can delay cleaning up the old program. The next `hive update` finishes that cleanup.

Any system:

```sh
hive update
```

<a id="backup"></a>

## 8. Make sure a backup exists

Hive makes a backup in `~/hive-backups` before each update. List the backups and check that a recent one is there.

Older Hive versions may not have made one. Before reinstalling, copy these yourself into a new folder: `~/.hive`, `~/.claude/settings.json`, `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, the Hive Skills in your apps, and each registered project's `.hive` folder. Leave out passwords, API keys, caches and running state.

If the backup fails, stop here and ask for help with the prompt at the bottom.

Any system:

```sh
hive storage backup list
```

<a id="reinstall"></a>

## 9. Reinstall the program (last resort)

Only when the steps above did not help. Reinstall with the same method as before (step 2). Reinstalling keeps your settings and knowledge.

Any system · npm:

```sh
npm install -g aigent-hive@latest
```

Windows · install script (PowerShell):

```sh
irm https://unpkg.com/aigent-hive@latest/install.ps1 | iex
```

macOS · Linux · install script:

```sh
curl --proto '=https' --tlsv1.2 -LsSf https://unpkg.com/aigent-hive@latest/install.sh | sh
```

<a id="path"></a>

## 10. Check the `hive` on your PATH again

Open a new terminal window and repeat step 1. The version must be the newest.

If an older `hive` still comes first, another installation is ahead of it on PATH. Ask for help with the prompt below rather than deleting it.

Any system:

```sh
hive --version
```

Windows:

```sh
where.exe hive
```

macOS · Linux:

```sh
which -a hive
```

<a id="settings-check"></a>

## 11. Check your settings and app connections

Look at the saved settings, then follow the migration guide. It lists anything still to move to the new version.

Any system:

```sh
hive setup --scope user --show --summary
```

Any system:

```sh
hive migration guide
```

<a id="ai-prompt"></a>

## 12. Ask an AI to help

Paste this into a Claude, Codex or other AI session. It replies in the language of your Hive settings, checks your installation first and stops whenever your approval or a choice is needed.

```text
Help me safely update Aigent Hive on this computer to the latest stable release.
Language: reply in the language set in my Hive settings. Check the `interface_language` value in `~/.hive/config/user-setup.yml` (or the language line in the Hive section of your instruction file such as CLAUDE.md or AGENTS.md). If you cannot find it, reply in the language I write to you in.
First, check the current Hive version, how it was installed, and where the `hive` I actually run is located.
Use https://aigent-hive-website.vercel.app/update.md as the official recovery reference, but only run commands that match my actual installation.
Before changing anything, confirm a backup exists and can be restored. Stop and ask me whenever my approval or a choice is needed. Never ask for passwords or API keys. Never delete or overwrite my settings, knowledge, or project files on your own.
After the new Hive is installed, run `hive migration guide` and follow it. At the end, report the version, user settings, host connections, and any remaining migration work.
```
