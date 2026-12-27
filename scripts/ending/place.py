"""TEMPORARY, for ticket 137: where a dump's crash was, as commands for the debugger."""
import struct, sys
data = open(sys.argv[1], "rb").read()
_, _, count, at = struct.unpack_from("<4I", data)
for n in range(count):
    kind, size, where = struct.unpack_from("<3I", data, at + 12 * n)
    if kind == 6:
        thread, _, code, flags, record, address, params, _ = struct.unpack_from("<IIIIQQII", data, where)
        how, place = struct.unpack_from("<2Q", data, where + 40)
        print(f".echo code {code:#x} reads={how == 0} from {place:#x}; ln {address:#x}; u {address - 0x24:#x} {address + 8:#x}; !address {place:#x}; q")
