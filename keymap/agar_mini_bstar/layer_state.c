// Tells QMK Coach which layers are on, so it can answer for the mode the keyboard is in (game mode, a
// numpad you switch on, another default layer). Read only: it reports state and changes nothing.
// Protocol: https://github.com/bstar/qmk-coach/blob/main/docs/layer-state.md
//   request  C7 51 43 4C 00 ...                     ("QCL", then 0)
//   reply    C7 51 43 4C 01 DD DD DD DD LL LL LL LL  (version 1, default_layer_state, layer_state, big-endian)
#include QMK_KEYBOARD_H
#include "via.h"

// This QMK passes VIA commands it doesn't know to raw_hid_receive_kb(). Newer QMK uses via_command_kb().
void raw_hid_receive_kb(uint8_t *data, uint8_t length) {
    if (length >= 13 && data[0] == 0xC7 && data[1] == 'Q' && data[2] == 'C' && data[3] == 'L') {
        uint32_t d = default_layer_state, l = layer_state;
        data[4] = 1;
        for (uint8_t i = 0; i < 4; i++) {
            data[5 + i] = d >> (24 - 8 * i);
            data[9 + i] = l >> (24 - 8 * i);
        }
        return;
    }
    data[0] = id_unhandled;
}
