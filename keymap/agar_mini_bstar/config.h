#pragma once
// Agar Mini (KBDFans, YDKB UniCore F1) with an always-on, dimmable, animated indicator light.
// Same USB IDs and Vial UID as the official Agar Mini Vial firmware.

#undef  PRODUCT_ID
#define PRODUCT_ID    0x2507
#undef  PRODUCT
#define PRODUCT     Agar Mini Keyboard (VIAL_BSTAR)
#define DYNAMIC_KEYMAP_LAYER_COUNT    8
#define FLASH_KEYMAP_COUNT    8
#define VIAL_KEYBOARD_UID    {0x2E, 0xE6, 0x0E, 0x23, 0x34, 0xEF, 0x99, 0x37}

#undef  RGBLIGHT_LIMIT_VAL
#define RGBLIGHT_LIMIT_VAL    128
#undef  RGBLED_NUM
#define RGBLED_NUM    16
#define PHY_INDICATOR_NUM    1
#define INDICATOR_FUNCT    {(1<<USB_LED_CAPS_LOCK)}
#define RGB_EXTRA_PROCESS_ENABLE

// Layout options (2 bytes): bit 9 space, 8 light mode, 6-7 effect, 3-5 brightness, 0-2 colour.
#define INDICATOR_EFFECTS
#define VIA_EEPROM_LAYOUT_OPTIONS_SIZE    2
// Default: 6U space, always on, slow breathe (12 s), 15%, cyan.
#define VIA_EEPROM_LAYOUT_OPTIONS_DEFAULT 0x036C

// Game mode is layer 5 (Fn + G toggles it): the light turns red while it is on. Hue is 0-255.
#define INDICATOR_GAME_LAYER 5
#define INDICATOR_GAME_HUE   0

// Pin the WS2812 bit timing to the official firmware's (GCC 15 otherwise turns every bit into a 1: white LED).
#define WS2812_YDKB_FIXED_TIMING
