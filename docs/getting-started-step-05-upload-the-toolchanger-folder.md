# Step 5 — Upload the `toolchanger` folder

Unzip the download. Inside it, `toolchanger/` is the package.

In Mainsail/Fluidd go to **Machine → Configuration**, create a folder named
`toolchanger`, and upload every file from the zip's `toolchanger/` folder. Keep the name
`toolchanger`; `[include toolchanger/*.cfg]` below expects it. To install under another
name, use `configure.py --folder NAME` in step 7. For an existing printer, do the
[conversion branch](bring-your-own-config.md) first and upload the converted
copy with the built `toolchanger/` folder.

---

**Continue to next step:** [Step 6 — Add the include line](getting-started-step-06-add-the-include-line.md)