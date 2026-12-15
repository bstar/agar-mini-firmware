#!/usr/bin/env python3
"""bin -> UF2 for the YDKB UniCore F1 bootloader (app at 0x08004000, family 0x9d5bcf10)."""
import struct, sys
BASE, FAMILY = 0x08004000, 0x9D5BCF10
def convert(data):
    n = (len(data) + 255) // 256
    out = bytearray()
    for i in range(n):
        chunk = data[i*256:(i+1)*256].ljust(256, b'\0')
        blk = struct.pack('<8I', 0x0A324655, 0x9E5D5157, 0x2000, BASE + i*256, 256, i, n, FAMILY)
        blk += chunk + b'\0' * (476 - 256) + struct.pack('<I', 0x0AB16F30)
        out += blk
    return bytes(out)
if __name__ == '__main__':
    open(sys.argv[2], 'wb').write(convert(open(sys.argv[1], 'rb').read()))
