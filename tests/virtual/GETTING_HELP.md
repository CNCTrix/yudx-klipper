# Getting help when a test fails

If a test prints an error, do **not** try to guess the fix and do not keep
repeating the same command. Report it so the exact line can be corrected.

This repository uses **GitHub Issues** for questions and bug reports.

### What this is, and is not

GitHub Issues is just a public message board on the GitHub website, like a
forum post. It is **not** connected to any AI, to this chat, to OpenCode, or to
the repository owner's computer. Opening an issue does not run any software and
does not give anyone access to anyone's machine or AI account. The repository
owner simply sees a message on the GitHub website and can choose whether to
reply.

## Step 1 — Capture the error

You have two choices.

**Option A — copy the text**

1. Click inside the black terminal window.
2. Select the text with your mouse by clicking and dragging over it.
3. In Ubuntu, press **Ctrl + Shift + C** to copy. In PowerShell, right-click and
   choose **Copy**.
4. Open Notepad, right-click and **Paste**, then save the file somewhere you can
   find it.

**Option B — take a screenshot**

Press **Windows key + Shift + S** (Windows) or your system's screenshot shortcut
(Linux), select the terminal window, and save the image.

## Step 2 — Open the issue page

In a browser, go to:

```text
https://github.com/CNCTrix/yudx-klipper/issues
```

Click the green **New issue** button.

## Step 3 — Fill in the form

Use this as a guide. Replace the words in `<...>` with your own details.

```text
Title: Test 1 failed at make menuconfig

Body:
Which test? Test 1
Which step? Step B3
What you expected: the blue settings menu to open
What happened: the screen showed "command not found"

Computer: Windows 11 with WSL2 Ubuntu
(or: Ubuntu 24.04, or Linux Mint, etc.)

Full output:
(paste everything you copied, or attach the screenshot)
```

For Test 3, also say which config you started from: a bundled example, or your
own `my_printer/` files.

## Step 4 — Privacy

Remove any passwords, Wi-Fi names, API keys or personal email addresses from
what you paste. Device IDs and serial paths are fine to show.

## Step 5 — Submit

Click **Submit new issue**. Someone maintaining the repository will see it and
can tell you exactly which line to change.

## If the repository no longer uses Issues

Use whatever support channel the repository owner lists in the main README.
The important part is always the same: say **which test**, **which step**, and
paste **the full output**.
