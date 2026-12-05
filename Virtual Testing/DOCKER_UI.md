# Test 2 — the Mainsail web page

This test does **not** use our YUDX files. It checks that Moonraker (the server)
and Mainsail (the web page) run on your own computer, using the upstream
[virtual-klipper-printer](https://github.com/mainsail-crew/virtual-klipper-printer)
project. It is optional.

## Prerequisites

- Docker Desktop, or Docker Engine plus the Compose plugin. On Linux, add your
  user to the `docker` group and log back in.
- The paste/terminal conventions from [Test 1](README.md) apply here too.

## Run it

```bash
git clone https://github.com/mainsail-crew/virtual-klipper-printer.git
cd virtual-klipper-printer
```

Replace the file `docker-compose.yml` with this content:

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

Then create `mainsail/config.json` (the folder `mainsail/` next to the compose
file):

```json
{
  "instancesDB": "json",
  "instances": [
    { "name": "Virtual Printer", "hostname": "printer", "port": 7125 }
  ]
}
```

Start it, then open **http://localhost:8081** in a browser:

```bash
docker compose up -d
```

The first start downloads the images and takes a few minutes. In the Mainsail
**Console** tab, type `STATUS` and press Enter — the pretend printer replies with
a status list, which proves the console works.

| What | Address |
|---|---|
| Mainsail web page | `http://localhost:8081` |
| Moonraker API | `http://localhost:7125` |
| Pretend webcam | `http://localhost:8110/?action=stream` |

Stop it when finished (nothing is lost, nothing on the computer changes):

```bash
docker compose down
```

## What this proves

That the web page and server run. It does **not** test the YUDX files — the
pretend printer uses its own example config. Our files are covered by
[Test 1](README.md) and [Test 3](REAL_PRINTER.md).
