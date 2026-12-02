# Test 2 — Mainsail and Moonraker (the web page)

This test has **nothing to do with the YUDX files**. It checks that the normal
Klipper web interface works on your computer. Think of it as a pretend printer
running inside a box on your computer.

- **Moonraker** is the behind-the-scenes server that talks to Klipper.
- **Mainsail** is the web page you open in a browser to control the printer.
- **Docker** is a program that runs that pretend box. Nothing is installed on
  a real printer and nothing is flashed.

## Step 1 — Install Docker

On Windows 11:

1. Search the web for **Docker Desktop download** and install it.
2. Accept the default options. It may ask you to restart.
3. After restarting, open Docker Desktop once and leave it running.

On Linux, install Docker and Docker Compose from your package manager, then
make sure your user can run docker commands.

## Step 2 — Get the pretend-printer project

This is a separate project made by the Mainsail team, not ours.

On Windows, open **PowerShell** (Start → type PowerShell → press Enter) and
type:

```powershell
git clone https://github.com/mainsail-crew/virtual-klipper-printer.git
cd virtual-klipper-printer
```

If `git` is not installed, go to the GitHub page in a browser, click the green
**Code** button, choose **Download ZIP**, unzip it, and open a PowerShell window
inside the unzipped folder. On Linux, use the same commands as above.

## Step 3 — Replace one file with the exact text below

In File Explorer, open the folder you just downloaded. Find the file called
`docker-compose.yml`.

1. Right-click it → **Open with** → **Notepad**.
2. Press **Ctrl+A** to select everything.
3. Paste this text exactly:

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

4. Press **Ctrl+S** to save, then close Notepad.

What this file does: it tells Docker to start two pretend machines — one with
Klipper + Moonraker, and one with the Mainsail web page.

## Step 4 — Create the Mainsail settings file

Still inside the `virtual-klipper-printer` folder:

1. Make a new folder called `mainsail`.
2. Inside it, make a new text file called `config.json`.

   On Windows, make sure it is really called `config.json`, not
   `config.json.txt`. In Notepad, choose **Save as type: All files**.

3. Open it and paste:

```json
{
  "instancesDB": "json",
  "instances": [
    { "name": "Virtual Printer", "hostname": "printer", "port": 7125 }
  ]
}
```

4. Save and close.

This tells Mainsail where to find the pretend printer.

## Step 5 — Start it

In PowerShell, make sure you are still inside the `virtual-klipper-printer`
folder, then type:

```powershell
docker compose up -d
```

Docker will download the pieces the first time. This can take several minutes.

`up` means start. `-d` means "run in the background", so you can close the
window.

## Step 6 — Open the web page

Open your browser and type these addresses:

| What | Address |
|---|---|
| Mainsail web page | `http://localhost:8081` |
| Moonraker behind-the-scenes API | `http://localhost:7125` |
| Pretend webcam | `http://localhost:8110/?action=stream` |

In Mainsail, look for a **Console** tab. Click it. It should behave like a
normal Klipper console. Type `STATUS` and press Enter — the pretend printer
should answer.

## Step 7 — Stop it

When you are finished, in PowerShell in the same folder, type:

```powershell
docker compose down
```

That turns everything off. Nothing on your computer is damaged.

## What Test 2 proves, and what it does not

It proves the web page and Moonraker work. It does **not** load our YUDX files.
The pretend printer uses its own example configuration. Our files are checked
in Test 1 and Test 3.
