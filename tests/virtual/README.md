# Virtual tests — plain-English start here

## What this is really about

These tests let you check our configuration files **without owning any of the
hardware**. Nothing is connected to your real printer. We are only asking:

- "Will Klipper read these files without complaining?"
- "Will the macros run without an error?"
- "Will this config drop onto an existing printer's setup?"

Think of it like proof-reading a recipe before you cook. It does not prove the
cake will taste good, but it catches missing ingredients and nonsense
instructions.

## The three tests

| Test | What it does | Where the instructions are |
|---|---|---|
| **Test 1** | Loads our config and runs the main macros | This file, Part B |
| **Test 2** | Starts the Mainsail web page and Moonraker | [DOCKER_UI.md](DOCKER_UI.md) |
| **Test 3** | Adds our files on top of a real printer's config | [REAL_PRINTER.md](REAL_PRINTER.md) |

Do **Test 1 first**. It catches the most errors.

## A few words you will see

| Word | Plain meaning |
|---|---|
| Terminal / console | A text window where you type commands and press Enter |
| Linux | An operating system, like Windows. Klipper's test tool is made for Linux |
| WSL2 | A way to run Linux *inside* Windows 11, without deleting Windows |
| Repo / repository | A folder holding the project (we call it `yudx-klipper`) |
| Dictionary | A small file describing a pretend circuit board so Klipper knows what pins exist |
| Macro | A saved Klipper command, like a custom button |
| `~` | Shortcut for your home folder in Linux (for example `/home/robert`) |

After every command below, **press Enter**.

---

# Part A — Set up your computer

## If your computer already uses Linux

1. Open a terminal (the black text window).
2. Copy and paste this, then press Enter:

   ```bash
   sudo apt update
   ```

   It refreshes the list of available programs. Type your password if asked.

3. Copy and paste this, then press Enter:

   ```bash
   sudo apt install -y git python3 python3-virtualenv python3-serial make gcc libncurses-dev
   ```

   This installs the tools we need. It may take a few minutes.

4. Continue with "Steps both computers do" below.

## If your computer uses Windows 11

1. Click the **Start** button, type **PowerShell**, right-click it, choose
   **Run as administrator**.
2. Copy and paste this, then press Enter:

   ```powershell
   wsl --install -d Ubuntu-24.04
   ```

3. Restart the computer if it asks.
4. After restarting, click Start, type **Ubuntu**, and open it.
5. It will ask you to make a Linux username and password. Write them down.
6. You now have a Linux terminal. Copy and paste this, then press Enter:

   ```bash
   sudo apt update
   sudo apt install -y git python3 python3-virtualenv python3-serial make gcc libncurses-dev
   ```

## Steps both computers do

You will end up with **two folders inside your Linux home folder**:

- `~/klipper` — the Klipper program
- `~/yudx-klipper` — our project

Copy these commands one line at a time:

```bash
git clone https://github.com/Klipper3d/klipper.git ~/klipper
virtualenv -p python3 ~/klippy-env
~/klippy-env/bin/pip install -r ~/klipper/scripts/klippy-requirements.txt
git clone https://github.com/CNCTrix/yudx-klipper.git ~/yudx-klipper
```

What each line does:

1. Downloads Klipper into a folder called `klipper`.
2. Makes a private Python workspace for Klipper (called `klippy-env`).
3. Installs the Python pieces Klipper needs into that workspace.
4. Downloads our project into a folder called `yudx-klipper`.

On Windows/WSL, do **not** put these folders in `C:\...`. Keep them in Linux,
which is what `~` means. You can still see them from Windows at
`\\wsl$\Ubuntu\home\<your-name>\yudx-klipper`.

---

# Part B — Test 1, step by step

## Step 1 — Make three pretend boards

Klipper needs to know what kind of circuit boards it is talking to. We give it
three descriptions (dictionaries). We are **not** flashing anything to real
boards.

### Make the first description

1. In the terminal, type:

   ```bash
   cd ~/klipper
   mkdir -p ~/yudx-klipper/tests/virtual/dict
   make menuconfig
   ```

2. A blue menu appears. Use the arrow keys to move. Use **Space** to tick a
   box. Use **Enter** to open a menu. Set these exactly:

   - tick **Enable extra low-level configuration options**
   - **Micro-controller Architecture** → STMicroelectronics STM32
   - **Processor model** → STM32F103
   - **Bootloader offset** → No bootloader
   - **Clock Reference** → 8 MHz crystal
   - **Communication interface** → USB (on PA11/PA12)

3. Press **Q** to leave the menu, then **Y** to save.

4. Build it and copy the description:

   ```bash
   make clean
   make
   cp out/klipper.dict ~/yudx-klipper/tests/virtual/dict/stm32f103.dict
   ```

   `make` prints lots of text for a minute. That is normal.

### Make the second description

1. Type `make menuconfig`.
2. Set:

   - Architecture → STMicroelectronics STM32
   - Processor model → STM32F446
   - Bootloader offset → No bootloader
   - Clock Reference → 8 MHz crystal
   - Communication interface → CAN bus (or USB, either is fine)

3. Press **Q**, then **Y**.
4. Type:

   ```bash
   make clean
   make
   cp out/klipper.dict ~/yudx-klipper/tests/virtual/dict/stm32f446.dict
   ```

### Make the third description

1. Type `make menuconfig`.
2. Set:

   - Architecture → Raspberry Pi RP2040/RP235x
   - Processor model → rp2040
   - Bootloader offset → 16KiB bootloader
   - Communication interface → CAN bus

3. Press **Q**, then **Y**.
4. Type:

   ```bash
   make clean
   make
   cp out/klipper.dict ~/yudx-klipper/tests/virtual/dict/rp2040.dict
   ```

You should now have three files in
`~/yudx-klipper/tests/virtual/dict/`: `stm32f103.dict`, `stm32f446.dict`,
`rp2040.dict`.

## Step 2 — Prepare our config for testing

Our real config contains placeholders like `__PROBE_PIN__` that must be real
pins before Klipper will read them. The preparation script makes **test copies**
with safe values. It never changes the real files.

Type:

```bash
cd ~/yudx-klipper
python tests/virtual/prepare.py
```

It prints a line for every file it copies. A new folder called `generated/`
appears inside `tests/virtual/`. That folder is ignored by Git.

If you later change anything in `toolchanger/`, run this command again.

## Step 3 — Run Test 1

Type these three lines, one at a time:

```bash
cd ~/klipper
~/klippy-env/bin/python scripts/test_klippy.py -d ~/yudx-klipper/tests/virtual/dict ~/yudx-klipper/tests/virtual/yudx.test -v
```

What that long line does: it starts Klipper with the pretend boards, reads our
config, and runs a short list of commands (dock test, tool change, pause,
resume, cancel).

### What you should see

At the end:

```text
All 1 test cases passed
```

That means the config loaded and the macros ran without errors.

### If it fails

The screen will show the exact line that broke. Copy the **whole** output into
a text file and send it to me. Do not try to guess the fix alone.

## What Test 1 cannot tell you

Nothing here gets hot, moves, or talks to a real CAN bus. It only checks the
instruction files. Real heaters, wires, docking and timing are checked later
on the actual machine.

---

# Where your own printer's files go

If you are converting a real printer, use the folder
[`my_printer/`](my_printer/README.md). It explains, very slowly, how to copy
`printer.cfg` and its included files from your printer into that folder, and
how to see which parts of your config clash with ours.

Then follow [Test 3](REAL_PRINTER.md).

---

# Part C — Tests 2 and 3

- [Test 2 — Mainsail and Moonraker](DOCKER_UI.md): completely different; it is
  about the web page, not our config. Use Docker.
- [Test 3 — Your printer's config](REAL_PRINTER.md): uses the same Linux setup
  as Test 1, plus a copy of a real config.
