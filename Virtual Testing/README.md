# Test 1 — from zero, one key at a time

This guide assumes you have **never** used a terminal before. Read Part 0 first.
Part 0 teaches you how to type commands. Part A sets up the computer. Part B runs
the test.

There are three tests in this folder. This file explains **Test 1** — the most
important one. The other two are [Test 2](DOCKER_UI.md) and
[Test 3](REAL_PRINTER.md).

If anything fails, follow [Getting help](GETTING_HELP.md). It explains exactly
how to report the problem on GitHub so it can be fixed.

---

## Part 0 — How to use this guide

### What a terminal is

A terminal is a plain text window. You type a command, press **Enter**, and the
computer replies with text. It does not look like a normal app. It does not
have buttons.

A typical prompt looks like this:

```text
robert@mycomputer:~$
```

That `$` is the cursor. It means "type here now".

### The two golden rules

1. **Click inside the terminal window first** before typing or pasting.
2. **Press Enter after every command.** Nothing happens until you press Enter.

### How to copy a command from this page

Every command is inside a dark box like this:

```bash
sudo apt update
```

On GitHub, look at the top-right corner of that dark box. There is a small
**copy icon** (two little rectangles). Click it. The command is now on your
clipboard.

If there is no copy icon (for example in the GitHub phone app), press and hold
on the text, choose **Select all**, then **Copy**.

### How to paste into the terminal

| Computer | How to paste |
|---|---|
| Ubuntu terminal (Linux) | Press **Ctrl + Shift + V**, or right-click and choose **Paste** |
| Windows PowerShell | Right-click and choose **Paste**, or press **Ctrl + V** in newer Windows Terminal |

Do **not** use plain **Ctrl + V** in the Ubuntu terminal — it does not work
there. Use Ctrl + Shift + V or right-click.

### What "one command at a time" means

This block has two commands:

```bash
sudo apt update
sudo apt install -y git python3
```

You do this:

1. Click in the terminal.
2. Copy the **first line only**.
3. Paste it.
4. Press **Enter**.
5. Wait until the `$` prompt comes back. It may print lots of text.
6. Then copy the **second line only**, paste it, press **Enter**, wait again.

Never paste two lines at once unless this guide says so.

### If a password is asked for

Some commands start with `sudo`. The computer may ask:

```text
[sudo] password for robert:
```

Type your Linux password and press Enter. While you type, **nothing appears on
the screen** — not even dots. That is normal. Keep typing, then press Enter.

---

## Part A — Set up the computer

### Option A — Your computer already runs Linux

1. Open a terminal. On most Linux systems press **Ctrl + Alt + T**, or find
   "Terminal" in the applications menu.
2. Click inside the terminal window.
3. Copy this single line, paste it, press Enter, and wait for the prompt to
   return:

   ```bash
   sudo apt update
   ```

4. Copy this single line, paste it, press Enter, and wait. It installs the
   programs we need and can take several minutes:

   ```bash
   sudo apt install -y git python3 python3-virtualenv python3-serial make gcc gcc-arm-none-eabi libncurses-dev
   ```

5. Go to "Steps both computers do" below.

### Option B — Your computer runs Windows 11

We will install a Linux system *inside* Windows. Windows stays installed.
Nothing is deleted.

1. Click the **Start** button (the Windows logo, bottom middle of the screen).
2. Type the word **PowerShell**.
3. In the search results, find **Windows PowerShell** or **PowerShell**.
4. **Right-click** it and choose **Run as administrator**. A window opens.
5. Click inside that window.
6. Copy this line, paste it (right-click → Paste), press Enter:

   ```powershell
   wsl --install -d Ubuntu-24.04
   ```

7. Wait. It may say it is installing. If it asks you to restart, restart.
8. After the restart, click **Start**, type **Ubuntu**, and press Enter.
9. A new window opens and asks for a **username**. Type a name in lowercase
   letters, for example `robert`, then press Enter.
10. It asks for a **password**. Type one, press Enter, type it again to
    confirm. While typing you will see nothing — that is normal.
11. You now have a Linux terminal. Copy this line, paste it with
    **Ctrl + Shift + V**, press Enter:

    ```bash
    sudo apt update
    ```

12. Copy this line, paste it, press Enter, and wait several minutes:

    ```bash
    sudo apt install -y git python3 python3-virtualenv python3-serial make gcc gcc-arm-none-eabi libncurses-dev
    ```

### Steps both computers do

You are now in a Linux terminal. We will create two folders:

- `~/klipper` — the Klipper program
- `~/yudx-klipper` — our YUDX project

The symbol `~` means "your home folder". You do not need to type your username.

Do these **four commands one at a time**. For each: copy one line → click the
terminal → paste → Enter → wait for the `$` prompt to return.

```bash
git clone https://github.com/Klipper3d/klipper.git ~/klipper
virtualenv -p python3 ~/klippy-env
~/klippy-env/bin/pip install -r ~/klipper/scripts/klippy-requirements.txt
git clone https://github.com/CNCTrix/yudx-klipper.git ~/yudx-klipper
```

#### How to know it worked

Type this command, press Enter:

```bash
ls
```

You should see `klipper` and `yudx-klipper` in the list of names printed. If one
is missing, stop and follow [Getting help](GETTING_HELP.md).

---

## Part B — Test 1, step by step

We will now make three small files. Each one describes a pretend circuit board.
Klipper needs them because there is no real board plugged in.

### Step B1 — Move into the Klipper folder

Copy this line, paste it, press Enter:

```bash
cd ~/klipper
```

The prompt changes so it shows you are in `klipper`. That is how you know it
worked.

### Step B2 — Make a folder for the pretend boards

Copy this line, paste it, press Enter:

```bash
mkdir -p "$HOME/yudx-klipper/Virtual Testing/dict"
```

No text appears. That means success. The folder was created.

### Step B3 — Open the settings screen for the first pretend board

Copy this line, paste it, press Enter:

```bash
make menuconfig
```

A blue-grey menu appears. **Use the keyboard, not the mouse.**

#### How to move in this menu

| Key | What it does |
|---|---|
| Up / Down arrow | Move the highlight |
| Enter | Open a menu or choose an item |
| Space | Tick or untick a checkbox |
| Q | Leave the menu |
| Y | Save after leaving |

#### Set these exactly

1. Use the down arrow until **Enable extra low-level configuration options**
   is highlighted. Press **Space**. A `*` appears. That means ticked.
2. Move to **Micro-controller Architecture** and press **Enter**. A list opens.
   Choose **STMicroelectronics STM32** with the arrow keys and press Enter.
3. Move to **Processor model**, press Enter, choose **STM32F103**, press Enter.
4. Move to **Bootloader offset**, press Enter, choose **No bootloader**, press
   Enter.
5. Move to **Clock Reference**, press Enter, choose **8 MHz crystal**, press
   Enter.
6. Move to **Communication interface**, press Enter, choose **USB (on
   PA11/PA12)**, press Enter.
7. Press **Q**. It asks to save. Press **Y**.

You are back at the `$` prompt.

### Step B4 — Build it and save its description

Do these three commands one at a time — copy, paste, Enter, wait:

```bash
make clean
make
cp out/klipper.dict "$HOME/yudx-klipper/Virtual Testing/dict/stm32f103.dict"
```

`make clean` removes old leftovers. `make` builds the description file and
prints a lot of text for about a minute. That is normal. `cp` copies the
finished description into the folder we made in B2.

### Step B5 — Second pretend board

1. Type `make menuconfig` and press Enter.
2. Set only these items:

   - **Micro-controller Architecture** → STMicroelectronics STM32
   - **Processor model** → STM32F446
   - **Bootloader offset** → No bootloader
   - **Clock Reference** → 8 MHz crystal
   - **Communication interface** → CAN bus (USB is also fine)

   Leave the "Enable extra low-level configuration options" box ticked.

3. Press **Q**, then **Y**.
4. Do these three commands one at a time:

   ```bash
   make clean
   make
   cp out/klipper.dict "$HOME/yudx-klipper/Virtual Testing/dict/stm32f446.dict"
   ```

### Step B6 — Third pretend board

1. Type `make menuconfig` and press Enter.
2. Set only these items:

   - **Micro-controller Architecture** → Raspberry Pi RP2040/RP235x
   - **Processor model** → rp2040
   - **Bootloader offset** → 16KiB bootloader
   - **Communication interface** → CAN bus

3. Press **Q**, then **Y**.
4. Do these three commands one at a time:

   ```bash
   make clean
   make
   cp out/klipper.dict "$HOME/yudx-klipper/Virtual Testing/dict/rp2040.dict"
   ```

### Step B7 — Check the three files exist

Copy this line, paste it, press Enter:

```bash
ls "$HOME/yudx-klipper/Virtual Testing/dict"
```

You should see exactly:

```text
rp2040.dict  stm32f103.dict  stm32f446.dict
```

If one is missing, go back to that step.

### Step B8 — Make test copies of our config

Our real config has placeholders like `__PROBE_PIN__`. Klipper will not read
them. The preparation script makes **copies** with safe values. It never
changes the real files.

Do these two commands one at a time:

```bash
cd ~/yudx-klipper
python "Virtual Testing/prepare.py"
```

You will see a line for each file it copies, each ending in `.cfg`. That is
success. A new folder called `generated/` now exists.

### Step B9 — Run the test

Copy this **whole line** (it is one command), paste it, and press Enter:

```bash
~/klippy-env/bin/python scripts/test_klippy.py -d "$HOME/yudx-klipper/Virtual Testing/dict" "$HOME/yudx-klipper/Virtual Testing/yudx.test" -v
```

It may print many lines. Wait for it to finish.

#### What success looks like

The last lines include:

```text
All 1 test cases passed
```

#### If it fails

You will see a line describing the error. Copy **everything** on the screen
and follow [Getting help](GETTING_HELP.md) to open an issue on GitHub.

### What Test 1 does not check

No heat, no motors, no real wiring, no CAN bus, no fuse limits. It only checks
that the instruction files make sense and the macros run.

---

## Next

- [Test 2 — Mainsail web page](DOCKER_UI.md)
- [Test 3 — your own printer config](REAL_PRINTER.md)
- [Where to put your own printer files](../Printer%20Config%20Converter/my_printer/README.md)
