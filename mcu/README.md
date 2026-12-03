# MCU connection options — CAN, USB, mixed, or direct

Klipper decides **CAN vs USB in the MCU firmware at build time**. It is not a
runtime toggle, so reflash the boards with the firmware for the interface you
choose before editing the config.

Pick **one** of these options:

| Option | File | When to use it |
|---|---|---|
| **CAN only** | [canbus.cfg.example](canbus.cfg.example) | Hydra on `can0` via a BTT U2C or Mellow FLY-UTOC USB-to-CAN adapter. Add the toolhead board only if you have fitted one. **The stock YUDX has no toolhead MCU** — its hotend wires run to the mainboard. The Mellow Fly Lite is an optional upgrade that fits the rear cavity under the rear cap. |
| **USB only** | [usb.cfg.example](usb.cfg.example) | Both boards on USB. Simplest wiring; adds a USB cable to the drag chain. **Not with the Mellow Fly Lite** — it has no USB runtime mode; this needs a different, USB-capable toolhead board. |
| **Mixed** | [mixed.cfg.example](mixed.cfg.example) | One board on CAN and the other on USB — e.g. frame-mounted Hydra on USB, moving toolhead on CAN. With the Fly Lite, only this arrangement works; the toolhead must stay on CAN, never USB. |
| **Direct umbilical (stock YUDX)** | [direct.cfg.example](direct.cfg.example) | No toolhead board at all — the shared extruder stepper, both toolhead fans and the Z probe are wired to the printer mainboard. Delete `[mcu toolhead]` instead of replacing it. This is the factory wiring; use it unless you have added a toolhead MCU. |

For CAN, USB or mixed, copy the chosen `[mcu]` blocks into
[`../toolchanger/00_config.cfg`](../toolchanger/00_config.cfg), replacing the
CAN blocks that ship there by default. For the direct umbilical, delete the
`[mcu toolhead]` block and re-pin the `toolhead:` references to mainboard pins
(see [direct.cfg.example](direct.cfg.example)).

Everything else in this package — pins, macros, heaters, fans, `save_variables`,
safety limits — is communication-agnostic.

> Keep exactly **one** `[mcu Hydra]` section and, unless you chose the direct
> umbilical, exactly **one** `[mcu toolhead]` section in `00_config.cfg`. Do
> not leave a CAN and USB block for the same board active.

## Finding your values

**CAN:** flash CAN firmware at 1,000,000 baud, terminate the bus with 120 Ω at
the two physical ends, then get UUIDs with:

```bash
~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
```

Replace `__HYDRA_CAN_UUID__` and `__TOOLHEAD_CAN_UUID__` with the reported IDs
(the toolhead one only applies if a toolhead board is fitted).

**USB-to-CAN adapters:** the BTT U2C and the Mellow FLY-UTOC are equivalent
choices here. The FLY-UTOC-1 connects to the host by USB-C and offers two
XH2.54-4P CAN sockets (CAN_H, CAN_L, 5 V, GND) and two KF128 screw terminals
(12–24 V, GND, CAN_H, CAN_L) for powering CAN devices. It has a built-in
120 Ω termination resistor, so do **not** fit another at that end — put the
second 120 Ω at the far end of the bus. If a CAN board is powered from its
own supply instead of the adapter, tie that supply's GND to the adapter's GND
for a common signal reference, and ground any cable shield at one end only.
Wiring details: [Mellow FLY-UTOC wiring](https://mellow.klipper.cn/en/docs/ProductDoc/ExtensionBoard/fly-utoc/wiring).

**USB:** flash the USB firmware variant for each USB-mode board (the Hydra, or
a USB-capable toolhead board — **not** the Mellow Fly Lite, which is CAN/RS232
only at runtime), plug them in, then list stable device paths with:

```bash
ls /dev/serial/by-id/
```

Replace `__HYDRA_USB_ID__` and, only if you fitted a USB-capable toolhead
board, `__TOOLHEAD_USB_ID__` with those full paths (example:
`usb-Klipper_stm32f446_1234567890-if00`). The Fly Lite has no USB path — keep
its `__TOOLHEAD_CAN_UUID__` instead.

## Firmware reminders

- **Hydra (CAN):** STM32F446, 32 KiB bootloader offset, 8 MHz crystal,
  CAN on PB8/PB9, 1,000,000 baud. Flash Katapult, then Klipper with `flashtool.py`.
- **Hydra (USB):** STM32F446, **no bootloader**, 8 MHz crystal,
  Communication interface **USB (PA11/PA12)**. Flash with
  `make flash FLASH_DEVICE=0483:df11`.
- **Toolhead board (optional):** only relevant if you have fitted one. Use the
  board vendor's firmware variant for the interface you selected. The Mellow
  Fly Lite is **CAN-only at runtime** (CAN/RS232; its Type-C port is for
  flashing), so use Mellow's CAN firmware and documented build settings for
  it — there is no Fly Lite USB firmware. USB mode requires a different
  toolhead board that supports USB Klipper firmware. With the stock direct
  wiring there is no toolhead firmware to build.

The YUDX itself has no firmware — the tool heads are passive.
