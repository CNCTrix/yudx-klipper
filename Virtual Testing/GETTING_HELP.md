# Getting help when a test fails

Do not guess at a fix and do not keep re-running the same command. Report it.

GitHub Issues is a public message board on the GitHub website: opening one does
not run software, connect to any AI, or give anyone access to your machine.

## Report it

1. **Copy the output.** Select it in the terminal and copy (Ubuntu:
   **Ctrl + Shift + C**; PowerShell: right-click → **Copy**). A screenshot works
   too.
2. **Open** <https://github.com/CNCTrix/yudx-klipper/issues> and click
   **New issue**.
3. **Fill in** which test, which step, what you expected, what happened, your
   operating system, and the full output:

```text
Which test?   Test 1
Which step?   Step 3, second board
Expected:     the blue settings menu to open
Happened:     "command not found"

Computer:     Windows 11 with WSL2 Ubuntu 24.04

Full output:
(paste everything, or attach the screenshot)
```

For Test 3, also say whether you started from a bundled example or your own
`my_printer/` files.

4. **Remove** passwords, Wi-Fi names, API keys and personal email addresses
   before posting. Device IDs and serial paths are fine to show.

That is all: the three things that make a report fixable are *which test*,
*which step* and *the full output*.
