"""Check that the Windows executable contains every image from the source ICO."""
from pathlib import Path
import struct
import sys
import pefile

def icon_images(path):
    raw = Path(path).read_bytes()
    reserved, kind, count = struct.unpack_from("<HHH", raw)
    if (reserved, kind) != (0, 1) or count < 2:
        raise ValueError("Expected a multi-resolution Windows icon.")
    images = set()
    for i in range(count):
        width, height, _, _, _, _, size, offset = struct.unpack_from("<BBBBHHII", raw, 6 + 16*i)
        if offset + size > len(raw):
            raise ValueError("Invalid ICO image bounds.")
        images.add(raw[offset:offset+size])
    return images

def verify(executable, ico):
    expected = icon_images(ico)
    with pefile.PE(str(executable)) as pe:
        resource_types = {entry.id: entry for entry in pe.DIRECTORY_ENTRY_RESOURCE.entries}
        if 14 not in resource_types or 3 not in resource_types:
            raise RuntimeError("Missing RT_GROUP_ICON or RT_ICON resources.")
        actual = set()
        for entry in resource_types[3].directory.entries:
            for language in entry.directory.entries:
                data = language.data.struct
                actual.add(pe.get_data(data.OffsetToData, data.Size))
        if not expected.issubset(actual):
            raise RuntimeError("The EXE does not contain all source icon images.")
    print(f"Verified {len(expected)} embedded icon images.")

if __name__ == "__main__":
    verify(Path(sys.argv[1]), Path(sys.argv[2]))
