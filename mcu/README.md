# MCU connection options — CAN, USB, or mixed

Klipper decides **CAN vs USB in the MCU firmware at build time**. It is not a
runtime toggle, so reflash the boards with the firmware for the interface you
choose before editing the config.

Pick **one** of these and copy its `[mcu]` blocks into
[`../toolchanger/00_config.cfg`](../toolchanger/00_config.cfg), replacing the
CAN blocks that ship there by default:

| Option | File | When to use it |
|---|---|---|
| **CAN only** | [canbus.cfg.example](canbus.cfg.example) | Both Hydra and toolhead board on `can0` via BTT U2C. Thin moving harness. |
| **USB only** | [usb.cfg.example](usb.cfg.example) | Both boards on USB. Simplest wiring; adds a USB cable to the drag chain. |
| **Mixed** | [mixed.cfg.example](mixed.cfg.example) | One board on CAN and the other on USB — e.g. frame-mounted Hydra on USB, moving toolhead on CAN. |

Everything else in this package — pins, macros, heaters, fans, `save_variables`,
safety limits — is communication-agnostic. Only the two `[mcu]` blocks change.

> Keep exactly **one** `[mcu Hydra]` and **one** `[mcu toolhead]` section in
> `00_config.cfg`. Do not leave a CAN and USB block for the same board active.

## Finding your values

**CAN:** flash CAN firmware at 1,000,000 baud, terminate the bus with 120 Ω at
the two physical ends, then get UUIDs with:

```bash
~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
```

Replace `__HYDRA_CAN_UUID__` and `__TOOLHEAD_CAN_UUID__` with the reported IDs.

**USB:** flash the USB firmware variant for each board, plug them in, then list
stable device paths with:

```bash
ls /dev/serial/by-id/
```

Replace `__HYDRA_USB_ID__` and `__TOOLHEAD_USB_ID__` with those full paths
(example: `usb-BigTreeTech_EBB36_V1.2_1234567890-if00`).

## Firmware reminders

- **Hydra (CAN):** STM32F446, 32 KiB bootloader offset, 8 MHz crystal,
  CAN on PB8/PB9, 1,000,000 baud. Flash Katapult, then Klipper with `flashtool.py`.
- **Hydra (USB):** STM32F446, **no bootloader**, 8 MHz crystal,
  Communication interface **USB (PA11/PA12)**. Flash with
  `make flash FLASH_DEVICE=0483:df11`.
- **Toolhead board:** use your vendor's CAN or USB firmware variant to match the
  blocks you selected (for EBB36 v1.2, BigTreeTech's build).

The YUDX itself has no firmware — the tool heads are passive.
