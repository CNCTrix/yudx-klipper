# Test 2 — UI-side virtual test (Docker Klipper + Moonraker + Mainsail)

This is **Test 2**. Test 1 (`README.md` in this folder) checks our Klipper
config and macros. Test 2 checks the **web UI stack**: Moonraker, Mainsail and
the console. Test 3 (`REAL_PRINTER.md`) checks integration with a real printer
config.

It runs on Windows 11 with Docker Desktop (WSL2 backend), or on any Linux
machine with Docker. It does not touch any physical printer or Klipper host.

## What this container actually is

`mainsail-crew/virtual-klipper-printer` is one Docker container holding:

- a simulated Klipper printer (a real `klippy.py` talking to a simulated AVR
  MCU via `simulavr`)
- **Moonraker** on port **7125** — the actual API Mainsail/Fluidd talk to
- a dummy webcam on port **8110**

It does **not** include Mainsail itself. We add a small Mainsail container
alongside it.

## What it tests, and what it does not

| Tested | Not tested |
|---|---|
| Moonraker starts and parses `moonraker.conf` | Our `toolchanger/` config files (the container uses its own AVR-based config) |
| Mainsail loads and connects to Moonraker | Real STM32/RP2040 pins, CAN, Hydra, Fly Lite |
| Console commands and macro buttons work | Real heaters, thermistors, endstops, docking |
| Spoolman connection and spool picker (if Spoolman is also run) | 120 W power, gear mechanics, tool-change timing |
| Webcam URLs respond | Any physical condition |

So this validates the **UI/Moonraker side**, while `test_klippy.py` validates
the **Klippy config/macros side**. Neither replaces a real printer.

## Setup on Windows 11

1. Install **Docker Desktop** with the WSL2 backend. Reboot if asked.
2. Clone the virtual printer repo and add a Mainsail service:

```powershell
git clone https://github.com/mainsail-crew/virtual-klipper-printer.git
cd virtual-klipper-printer
```

3. Edit `docker-compose.yml` and add this service under `services:`:

```yaml
  mainsail:
    image: ghcr.io/mainsail-crew/mainsail
    container_name: mainsail
    ports:
      - "8081:80"
    volumes:
      - "./mainsail/config.json:/usr/share/nginx/html/config.json"
    networks:
      - dev_net
```

4. Create `mainsail/config.json` in the same folder:

```json
{
  "instancesDB": "json",
  "instances": [
    { "name": "Virtual Printer", "hostname": "printer", "port": 7125 }
  ]
}
```

5. Start both containers:

```powershell
docker compose up -d
docker ps
```

6. Open in a browser:

- **Mainsail:** `http://localhost:8081`
- **Moonraker API:** `http://localhost:7125`
- **Webcam stream:** `http://localhost:8110/?action=stream`

In Mainsail, open the Console tab. You should see a connected printer with
the simulated MCU. This is where you would confirm that console commands and
macro buttons behave normally in the UI.

To stop everything: `docker compose down`.

## Important limitation: this is not our config

The container's `printer.cfg` is the project's own AVR/simulavr example. It
does **not** contain our `toolchanger/` files, and you cannot drop those files
in unchanged — they use STM32 and RP2040 pin names (`Hydra:PE9`,
`toolhead:gpio24`) that do not exist on the simulated AVR MCU.

That is why two tests are needed:

- **`test_klippy.py`** validates our actual config files with the right MCU
  dictionaries.
- **This container** validates that Moonraker/Mainsail and the console work.

If you later want our macros visible in Mainsail, the next step would be a
separate AVR-pin-adapted copy of the config for this container. That is extra
work and is not done here.

## Spoolman (optional)

To check the spool UI, run Spoolman separately (for example with Docker on
port 7912) and put this in the container's `moonraker.conf`:

```ini
[spoolman]
server: http://host.docker.internal:7912
```

(`host.docker.internal` reaches a service running on the Windows host from
inside Docker. On Linux use the host's actual IP or `network_mode: host`.)
Restart the container, then Mainsail should offer the spool picker. Our
`SET_TOOL_SPOOL` / `SET_ACTIVE_SPOOL` macros still live in Klippy, not here.

## Sources

- [virtual-klipper-printer](https://github.com/mainsail-crew/virtual-klipper-printer)
- [Mainsail Docker setup](https://docs.mainsail.xyz/setup/getting-started/docker)
- [Spoolman](https://github.com/Donkie/Spoolman)
