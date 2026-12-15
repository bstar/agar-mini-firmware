#!/usr/bin/env python3
"""Read the keymap off a connected Agar Mini (Linux, hidraw) into data/keymap.json, for scripts/gen_keymap.py.
Works with the stock Vial firmware and with this one."""
import glob, json, os, pathlib, select, sys

def find_raw_hid():
    for h in sorted(glob.glob('/sys/class/hidraw/hidraw*')):
        if '00009D5B:00002507' in open(h + '/device/uevent').read() and \
           open(h + '/device/report_descriptor', 'rb').read()[:3] == b'\x06\x60\xff':
            return '/dev/' + os.path.basename(h)
    sys.exit('Agar Mini raw HID interface not found')

f = os.open(find_raw_hid(), os.O_RDWR)
def cmd(*b):
    os.write(f, bytes([0] + list(b)) + bytes(32 - len(b)))
    r, _, _ = select.select([f], [], [], 3)
    if not r: sys.exit('keyboard did not answer')
    return os.read(f, 32)

rows, cols, layers = 14, 8, cmd(0x11)[1]
size = rows * cols * layers * 2
buf = b''
for off in range(0, size, 28):
    n = min(28, size - off)
    buf += cmd(0x12, off >> 8, off & 0xFF, n)[4:4 + n]
keymap = [buf[i] << 8 | buf[i + 1] for i in range(0, size, 2)]
out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent / 'data/keymap.json')
json.dump({'rows': rows, 'cols': cols, 'layers': layers, 'keymap': keymap}, open(out, 'w'))
print(f'wrote {layers} layers to {out}')
