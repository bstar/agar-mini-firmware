# Agar Mini firmware: an indicator light that stays on, dims, and breathes

Custom QMK/Vial firmware for the **KBDFans Agar Mini** (YDKB UniCore F1 controller, STM32F103).

The stock firmware only lights the indicator LED while Caps Lock is on. You can use it as a "keyboard is on" light by having the computer keep Caps Lock lit, but that needs software running on every computer you plug into. This firmware makes the light a setting stored on the keyboard. It is configured from Vial's **Layout** tab, the same way on any OS, and nothing needs to run on the host.

Unofficial. Not affiliated with KBDFans or YDKB. Tested on one board.

## What it adds

Four options in Vial's Layout tab, alongside the stock space-bar option:

| Option | Choices |
|---|---|
| **Light** | With Caps Lock (stock behaviour) · Always on |
| **Light effect** | Steady · Slow breathe (12 s) · Breathe (3 s) · Pulse (1.5 s) |
| **Light brightness** | 100% · 70% · 50% · 35% · 25% · 15% · 8% · 4% |
| **CapsLock Color** | Red · Orange · Yellow · Green · Cyan · Blue · Violet · White |

- Breathing is squared, so the fade looks even to the eye. It bottoms out at a faint glow rather than going dark.
- Very low brightness levels never round a colour down to black.
- **Game mode:** the light turns red while layer 5 is on, and goes back to your colour when it is off. It shows even if the light is set to follow Caps Lock. Change the layer and hue with `INDICATOR_GAME_LAYER` and `INDICATOR_GAME_HUE` in `config.h`.
- The light switches off while the host is asleep or the keyboard is suspended.
- Any underglow LEDs are kept dark (the Agar Mini's stock Vial definition exposes no underglow).
- Everything else is the stock `ydkb/unicore_f1` firmware:
  - same USB IDs (9D5B:2507) and Vial UID, so Vial recognises it
  - Vial, QMK settings, tap dance, key overrides and Snap Tap keycodes
  - the 8 layers
- It can tell [QMK Coach](https://github.com/bstar/qmk-coach) which layers are on, so the app answers for the mode the keyboard is in, such as a game mode you switch on. The command only reads. See [layer-state.md](https://github.com/bstar/qmk-coach/blob/main/docs/layer-state.md).

The defaults after flashing are 6U space, always on, steady, 4%, Cyan.

### Layout option bits

The options word is 2 bytes; the stock firmware uses 1. The bits are:

| Bits | Meaning |
|---|---|
| 0–2 | Colour |
| 3–5 | Brightness |
| 6–7 | Effect |
| 8 | Always on |
| 9 | 6U space |

### The built-in keymap is mine

`keymap/agar_mini_bstar/keymap.c` is generated from the keymap on my board (`data/keymap.json`): Vim arrows, plus a layer of workspace keys. Flashing a new build resets the keyboard's stored keymap to the built-in one, so build with your own:

```sh
./scripts/dump-keymap.py      # read your board's keymap into data/keymap.json (Linux; untested so far)
./scripts/gen_keymap.py       # regenerate keymap.c and vial.json from it
```

Otherwise flash, then put your layout back from a Vial `.vil` backup.

## Flashing

1. Save your layout in Vial (File → Save current layout) first. Flashing resets it.
2. Unplug the keyboard. Hold **Esc** and plug it in. A small USB drive appears (on Linux it is named `UniCore-F1`).
3. Copy `agar_mini_bstar.uf2` onto it. The keyboard restarts by itself.

You can download the UF2 from the [releases](../../releases) page or build it yourself (see below).

**Going back.** Do the same with the official KBDFans firmware, from the Agar Mini downloads on kbdfans.com. The UF2 bootloader isn't touched by flashing. The hold-Esc check also runs at power-on, before any of this firmware's light code, so you can always get back.

## Building

Needs [Nix](https://nixos.org/) and nothing else installed:

```sh
./scripts/build.sh
```

The script:

1. fetches [djcastaldo/qmk_agar](https://github.com/djcastaldo/qmk_agar) at a pinned commit into `qmk/`, with the submodules it needs;
2. applies `patches/`;
3. copies in `keymap/agar_mini_bstar/`;
4. builds with ARM GCC from nixpkgs;
5. writes `build/agar_mini_bstar.uf2` with `scripts/bin2uf2.py`.

The converter's output is byte-identical to the official UF2 when it is given the official binary.

| Path | What it is |
|---|---|
| `patches/0001-unicore_f1-indicator-effects.patch` | The light options, brightness and animation in `keyboards/ydkb/unicore_f1/led.c`. Everything is behind `INDICATOR_EFFECTS`, so other keymaps on this controller build as before. |
| `patches/0002-ws2812-fixed-ydkb-timing.patch` | The LED timing fix below, behind `WS2812_YDKB_FIXED_TIMING`. |
| `keymap/agar_mini_bstar/` | `config.h` (USB IDs, option defaults, feature switches), `rules.mk`, `layer_state.c` (the QMK Coach layer state command), and the generated `keymap.c` and `vial.json`. |
| `scripts/agar-light.py` | Changes the light from the command line on Linux, e.g. `agar-light.py 4 5 1 1` for Cyan, 15%, slow breathe, always on. |

## Why the first build glowed white: GCC 15 vs. bit-banged WS2812

The indicator is a WS2812 LED driven by bit-banging B15. A 0 bit and a 1 bit differ only in how long the line stays high, and QMK times those pulses with loops of `nop`s.

The official firmware was built with an older GCC:
- **0-bit high:** 12 straight `nop`s
- **1-bit high:** a 3-pass loop

GCC 15 compiled the 2-pass wait for the 0-bit high into a compare-and-branch loop. On an STM32F103 running from flash with wait states, those taken branches stretch the pulse. The LED then read every 0 as a 1, so every colour came out as full white, and turning the light off did nothing either.

Patch 0002 writes those delays as inline assembly copied from the official binary, so the timing no longer depends on the compiler. If you build this QMK tree with a recent GCC and your WS2812 LEDs go white, this is probably why.

## Credits and license

- Based on [djcastaldo/qmk_agar](https://github.com/djcastaldo/qmk_agar), a QMK/Vial fork with YDKB's UniCore F1 code. Those come from [QMK](https://github.com/qmk/qmk_firmware) and [Vial](https://github.com/vial-kb/vial-qmk).
- GPL-2.0-or-later, like QMK; see `LICENSE`.
