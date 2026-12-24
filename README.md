# Meridian 87

A tenkeyless mechanical keyboard with my own PCB, a Raspberry Pi Pico running QMK, and a rotary encoder where the Pause key would be. 85 soldered keys, a Tsangan-style bottom row with a 7u spacebar, screw-in stabilizers, and a 3D-printed case with a 7° typing angle.

![Meridian 87 PCB](images/pcb_angle.png)

## Why This Was Made

After building the Xeon Horizon macropad, I wanted to go all the way and design a full-size keyboard myself: the PCB, the plate, the case and the firmware, instead of buying one off the shelf.

## What It Does

- 85-key ANSI TKL layout with a Tsangan-style bottom row: 1.5u Ctrl, 1u Win, 1.5u Alt, 7u Space, 1.5u Alt, 1u Fn, 1.5u Ctrl
- Rotary encoder in the Pause slot: turn for volume, press to mute
- Hold Fn and the knob skips tracks; press it to play/pause
- Fn layer with media keys, screen brightness, Pause, a Win-key lock for gaming, an NKRO toggle and a bootloader shortcut
- Remap every key live in the browser with VIA, no recompiling
- N-key rollover over USB

![Top of the PCB](images/pcb_top.png)

## Firmware

**QMK, with the VIA keymap.** The RP2040 on the Pico is a first-class QMK target, QMK handles the 6×17 diode matrix and the EC11 encoder natively, and VIA lets you remap keys and the knob from a browser. There's no wireless, RGB or display on this board.

Prebuilt firmware is in [production/](production):

| File | Use it for |
| --- | --- |
| `meridian87_via.uf2` | Recommended. Remappable in VIA |
| `meridian87_default.uf2` | Fixed keymap, no VIA |

### Flashing

1. Use a Micro-USB data cable. Hold the **BOOTSEL** button on the Pico and plug it into the PC.
2. Release BOOTSEL when the `RPI-RP2` drive appears.
3. Copy `production/meridian87_via.uf2` to that drive. The drive disappears and the Pico reboots as a keyboard.
4. Open a text editor and test a few keys. Use `meridian87_default.uf2` instead only if you do not want VIA.

Once QMK is on the board you can skip the button: hold **Esc** while plugging in, or press **Fn + Esc**.

### Remapping with VIA

1. Open [usevia.app](https://usevia.app) in Chrome or Edge.
2. Go to Settings and turn on **Show Design tab**.
3. In Design, choose **Load Draft Definition** and pick [`FIRMWARE/meridian87_via.json`](FIRMWARE/meridian87_via.json).
4. Go to Configure and authorize the keyboard.

### Building From Source

1. Install [QMK MSYS](https://msys.qmk.fm/) on Windows, open it and run `qmk setup`.
2. Copy the `FIRMWARE` folder to `qmk_firmware/keyboards/meridian87`.
3. Build:
   ```
   qmk compile -kb meridian87 -km via
   ```

   Use `qmk compile -kb meridian87 -km default` for the fixed keymap. The `.uf2` lands in the `qmk_firmware` folder.

   To compile and flash in one step, enter the bootloader first and run `qmk flash -kb meridian87 -km via`.

If the knob skips or moves two steps per click, change `"resolution": 4` to `2` in `keyboard.json`. If volume goes the wrong way, swap `pin_a` and `pin_b`.

### Fn Layer

| Keys | Action |
| --- | --- |
| Fn + Esc | Bootloader (for flashing) |
| Fn + F1 / F2 | Screen brightness down / up |
| Fn + F5 / F6 / F7 / F8 | Previous / Play-Pause / Next / Stop |
| Fn + F9 / F10 / F11 | Mute / Volume down / Volume up |
| Fn + Scroll Lock | Pause |
| Fn + Win | Win-key lock |
| Fn + N | Toggle N-key rollover |
| Fn + turn knob | Previous / next track |
| Fn + press knob | Play / Pause |

## Pin Map

Raspberry Pi Pico, diodes COL2ROW (cathode toward the row).

| Signal | Pico GPIO |
| --- | --- |
| COL0 – COL16 | `GP0` – `GP16` |
| ROW0 – ROW5 | `GP17` – `GP22` |
| Encoder A | `GP27` |
| Encoder B | `GP26` |
| Encoder common | `GND` |
| Encoder push | Matrix row 0, column 16 |

## Case and Plate

**Print these repaired files:**

- **Case bottom:** [`production/Case_Bottom.step`](production/Case_Bottom.step), 400.12 × 150.9 × 36.4 mm, with 4 mm walls and a 7° typing angle.
- **Switch plate:** [`production/Case_Top.step`](production/Case_Top.step), 400.12 × 150.9 × 1.5 mm. It sits on the case rim and is held with double-sided tape.

The files in `CAD/` are identical copies. `CAD/TKL_CASE.f3z` and `CAD/TKL_CASE.step` are the original reference assembly; do not print the old `Plate_Reference` body from that assembly. `CAD/repair_case.py` applies the two repairs to the individual STEP exports.

### Repairs Already Applied

- **Rear USB opening:** 16 × 11 mm with 2 mm corner radii, centred at X `389.587`, Z `13.5` on the rear wall at Y `-58.289`. The cut passes through the wall so a Micro-USB plug can reach the Pico.
- **Pico clearance window:** a 25 × 56.5 mm through-window with 2 mm corner radii, centred at X `389.587`, Y `-90.62`. It leaves about 8.7 mm at the plate's right edge and 4.1 mm at the rear edge, and does not cover the switch cutouts.
- **Plate export:** `Case_Top.step` now contains one valid solid. The empty export has been replaced in both `CAD/` and `production/`.

![Repaired rear USB opening](images/case_usb_repair.png)

![Pico clearance window in the plate](images/plate_pico_relief.png)

### Repeating the Repairs in Fusion

All coordinates below are in millimetres in the original assembly coordinate system.

1. Open `CAD/TKL_CASE.f3z`. For the USB cut, activate `Case_Bottom` and sketch on the outer rear face at Y `-58.289`.
2. Draw a 16 × 11 rectangle centred at X `389.587`, Z `13.5`. Add 2 mm corner fillets, then extrude-cut through the wall along Y. A 12 mm cutter depth crosses the wall.
3. For the Pico relief, activate `Plate_Reference` and sketch on its top face at Z `22.585`.
4. Draw a 25 × 56.5 rectangle centred at X `389.587`, Y `-90.62`. Add 2 mm corner fillets and cut downward through the full 1.5 mm plate.
5. Export `Case_Bottom` and the repaired plate separately as STEP, replacing the files in `production/`. Each export must contain exactly one solid.

Before printing, check that your actual USB plug housing passes through the opening, the plate is still 1.5 mm thick, and the Pico does not intersect the plate in an interference check. The case is longer than a typical printer bed and needs a bed at least 400 mm long or a split print.

## Assembly

1. Solder all 86 `1N4148` diodes on the underside of the PCB. Put the striped cathode toward the square pad, matching the silkscreen, then trim the leads.
2. Solder the two 20-pin header strips and the Pico. Its Micro-USB socket must face the rear USB opening. Flash the VIA firmware now, before fitting the plate.
3. Install the four 2u stabilizers and the 7u spacebar stabilizer.
4. Fit the plate after the Pico is installed, passing the Pico through its clearance window. Insert the switches and encoder through the plate into the PCB, check that every pin is straight, and solder them.
5. Connect USB and test every key, the encoder push button and both rotation directions in VIA before closing the case.
6. Place the plate/PCB assembly into the case bottom and connect the cable through the rear opening.
7. Apply thin double-sided VHB tape to the case rim, keeping it clear of the USB opening and Pico window, then press the plate down. Add rubber feet underneath.

Do not try to slide the Pico sideways under an already taped plate. Remove the plate first if the Pico needs to come out.


## Bill of Materials

Prices were checked on 10 Nov 2026. USD is at ₹93.93 per dollar. Full links and notes are in [BOM.csv](BOM.csv).

| Name | Purpose | Qty | Cost (INR) | Cost (USD) | Distributor |
| --- | --- | ---: | ---: | ---: | --- |
| PCB, 2-layer, black, HASL (MOQ 5) | Main board | 5 | ₹2,630.04 | $28.00 | JLCPCB |
| PCB shipping (E-POST) | Delivery | 1 | ₹2,096.52 | $22.32 | JLCPCB |
| Raspberry Pi Pico | Microcontroller | 1 | ₹384.00 | $4.09 | Robu |
| 1x40 male header | Pico mounting | 2 | ₹16.00 | $0.17 | Robu |
| 1N4148 diode, DO-35 (onsemi) | Matrix diodes | 100 | ₹309.00 | $3.29 | Robu |
| EC11 encoder with switch, 20 mm | Volume knob | 1 | ₹58.00 | $0.62 | Robu |
| Knob, 15 mm | Encoder cap | 1 | ₹19.00 | $0.20 | Robu |
| Micro-USB data cable | Connect to PC | 1 | ₹49.00 | $0.52 | Robu |
| Outemu Peach v3 silent linear (10-pack) | Switches | 10 | ₹1,600.00 | $17.03 | Neomacro |
| Glorious GOAT screw-in stabilizers | 4 × 2u + 7u | 1 | ₹699.30 | $7.44 | Meckeys |
| Keychron Cherry PBT keycaps, Camel | Keycaps (incl. 7u + 1.5u mods) | 1 | ₹2,969.10 | $31.61 | Credkeys |
| Solder wire 60/40, 50 g | Consumable | 1 | ₹377.00 | $4.01 | Robu |
| Flux paste, 10 g | Consumable | 1 | ₹21.00 | $0.22 | Robu |
| Rubber bumper feet (100) | Anti-slip (optional) | 1 | ₹111.00 | $1.18 | Amazon.in |
| Case bottom + plate, 3D printed | Case | 1 | not priced | not priced | Printing Legion |
| Double-sided tape | Holds the plate | 1 | not priced | not priced | Self-sourced |

**Grand Total:** ₹11,338.96 ($120.72). This excludes the 3D prints, tape, and any customs duty on the PCB.
