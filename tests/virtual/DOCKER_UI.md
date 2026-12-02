# Test 2 — the Mainsail web page, step by step

Read [Part 0 of Test 1](README.md#part-0--how-to-use-this-guide) first. It
explains how to copy, paste and press Enter. The rules are the same here.

This test does **not** use our YUDX files. It only checks that the normal
Klipper web page (Mainsail) and its server (Moonraker) can run on your computer.
Nothing is connected to a real printer.

## What the pieces are

| Name | Plain meaning |
|---|---|
| Docker | A program that runs a pretend computer inside your computer |
| Container | That pretend computer |
| Moonraker | The behind-the-scenes server the web page talks to |
| Mainsail | The web page you open in a browser |

---

## Step 1 — Install Docker

**Windows 11:**

1. Open your browser and go to `https://www.docker.com/products/docker-desktop/`.
2. Click **Download for Windows**.
3. Run the downloaded file. Accept the default choices.
4. If it asks you to restart, restart.
5. After restarting, click Start, type **Docker**, and open Docker Desktop.
   Leave it running in the background.

**Linux:**

Install Docker and Docker Compose using your system's package manager, then
make sure your user is allowed to run docker commands. If you are not sure,
tell me which Linux version you have and I will give you the exact commands.

---

## Step 2 — Download the pretend-printer project

**On Windows:**

1. Click Start, type **PowerShell**, press Enter. A blue or black text window
   opens. Click inside it.
2. Copy this line, paste it with a right-click, press Enter:

   ```powershell
   git clone https://github.com/mainsail-crew/virtual-klipper-printer.git
   ```

   Wait for the `$` prompt to return. If it says `git` is not recognised, skip
   to the "If git is missing" box below.

3. Copy this line, paste it, press Enter:

   ```powershell
   cd virtual-klipper-printer
   ```

   The prompt now shows that folder name. That is how you know it worked.

### If git is missing

1. Open the browser and go to
   `https://github.com/mainsail-crew/virtual-klipper-printer`.
2. Click the green **Code** button, then **Download ZIP**.
3. Find the ZIP in your Downloads folder. Right-click it → **Extract All** →
   **Extract**.
4. Open the extracted folder. In the folder's address bar, type `powershell`
   and press Enter. That opens PowerShell already inside the folder. Continue
   at Step 3.

**On Linux:** use the two commands from Step 2 in a terminal.

---

## Step 3 — Open File Explorer in that folder

In PowerShell, copy this line, paste it, press Enter:

```powershell
explorer .
```

A normal Windows file window opens showing the files we just downloaded. This
is much easier than editing files inside a text terminal.

---

## Step 4 — Replace `docker-compose.yml`

In the file window:

1. Find the file named `docker-compose.yml`.
2. **Right-click** it → **Open with** → **Notepad**.
3. In Notepad press **Ctrl + A**. The whole file turns highlighted.
4. Press **Delete**. The window becomes empty.
5. Select all the text in the box below (click the copy icon on its top-right),
   then paste it into the empty Notepad window:

```yaml
services:
  printer:
    container_name: printer
    image: ghcr.io/mainsail-crew/virtual-klipper-printer:latest
    volumes:
      - ./printer_data:/home/printer/printer_data:delegated,Z
    ports:
      - "7125:7125"
      - "8110:8080"
    networks:
      - dev_net
    tmpfs:
      - /tmp:noexec
      - /home/printer/printer_data/comms:noexec

  mainsail:
    image: ghcr.io/mainsail-crew/mainsail
    container_name: mainsail
    ports:
      - "8081:80"
    volumes:
      - "./mainsail/config.json:/usr/share/nginx/html/config.json"
    networks:
      - dev_net

networks:
  dev_net:
    driver: bridge
```

6. Press **Ctrl + S** to save. Close Notepad.

This file tells Docker: "start one pretend printer and one web page".

---

## Step 5 — Make the settings file

Still in the file window you opened with `explorer .`:

1. Right-click in empty space → **New** → **Folder**. Name it `mainsail`.
2. Open that folder. Right-click → **New** → **Text Document**. Name it
   `config.json`.

   Windows often hides the `.txt` ending. After naming it, check that the icon
   shows a JSON/text file and that the name is exactly `config.json`, not
   `config.json.txt`. If needed, in Notepad use **Save as**, choose **Save as
   type: All files**, and type `config.json`.

3. Open `config.json` in Notepad.
4. Select all in the box below, copy, and paste into Notepad:

```json
{
  "instancesDB": "json",
  "instances": [
    { "name": "Virtual Printer", "hostname": "printer", "port": 7125 }
  ]
}
```

5. Press **Ctrl + S** and close Notepad.

This tells Mainsail where to find the pretend printer.

---

## Step 6 — Start the pretend printer

Go back to PowerShell. Make sure it is still inside the
`virtual-klipper-printer` folder (the prompt shows that name).

Copy this line, paste it, press Enter:

```powershell
docker compose up -d
```

The first time, Docker downloads files. This can take several minutes. When it
finishes you get the prompt back. That means it started.

`up` = start. `-d` = keep running in the background so you can close the window.

---

## Step 7 — Open the web page

Open your browser (Chrome, Edge, Firefox — any).

In the address bar at the top, type exactly:

```text
http://localhost:8081
```

Press Enter. You should see the Mainsail interface.

Look for a **Console** tab, usually at the bottom of the left-hand panel. Click
it. Type the word `STATUS` and press Enter. The pretend printer should reply
with a list of information. That proves the console works.

Other useful addresses:

| What | Address |
|---|---|
| Mainsail web page | `http://localhost:8081` |
| Behind-the-scenes server | `http://localhost:7125` |
| Pretend webcam stream | `http://localhost:8110/?action=stream` |

---

## Step 8 — Stop it

When finished, go back to PowerShell in that same folder, copy this line,
paste it, press Enter:

```powershell
docker compose down
```

Everything stops. Nothing on your computer is damaged.

---

## What this proves

It proves the web page and the server work. It does **not** test our YUDX files.
The pretend printer uses its own example configuration. Our files are checked
in [Test 1](README.md) and [Test 3](REAL_PRINTER.md).
