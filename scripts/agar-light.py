#!/usr/bin/env python3
"""Set the Agar Mini (VIAL_BSTAR firmware) light: agar-light.py [colour 0-7] [brightness 0-7] [effect 0-3] [always 0/1]
Colours: 0 red 1 orange 2 yellow 3 green 4 cyan 5 blue 6 violet 7 white. Brightness 0=100% .. 7=4%.
Effects: 0 steady 1 slow breathe 2 breathe 3 pulse. With no arguments, prints the current setting."""
import os, sys, glob, select
def find():
    for h in sorted(glob.glob('/sys/class/hidraw/hidraw*')):
        ue = open(h + '/device/uevent').read()
        if '00009D5B:00002507' in ue and open(h + '/device/report_descriptor', 'rb').read()[:3] == b'\x06\x60\xff':
            return '/dev/' + os.path.basename(h)
dev = find()
if not dev: sys.exit('Agar Mini not found: is it plugged into this computer?')
f = os.open(dev, os.O_RDWR)
def cmd(*b):
    os.write(f, bytes([0] + list(b)) + bytes(32 - len(b)))
    r, _, _ = select.select([f], [], [], 3)
    return os.read(f, 32) if r else None
cur = int.from_bytes(cmd(0x02, 0x02)[2:6], 'big')
if len(sys.argv) > 1:
    a = [int(x) for x in sys.argv[1:]] + [None] * 4
    v = cur
    for val, shift, mask in ((a[0], 0, 7), (a[1], 3, 7), (a[2], 6, 3), (a[3], 8, 1)):
        if val is not None: v = (v & ~(mask << shift)) | ((val & mask) << shift)
    cmd(0x03, 0x02, *v.to_bytes(4, 'big'))
    cur = int.from_bytes(cmd(0x02, 0x02)[2:6], 'big')
print(f'{dev}: options 0x{cur:04X} colour {cur&7} brightness {(cur>>3)&7} effect {(cur>>6)&3} always {(cur>>8)&1}')
