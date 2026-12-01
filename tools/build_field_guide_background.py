#!/usr/bin/env python3

import argparse
import struct
import zlib
from pathlib import Path

WIDTH = 240
HEIGHT = 160
TILE_SIZE = 8
MAP_WIDTH = 32
MAP_HEIGHT = 32
PALETTE_SLOT = 1


def paeth(a, b, c):
    p = a + b - c
    pa = abs(p - a)
    pb = abs(p - b)
    pc = abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def read_indexed_png(path):
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{path} is not a PNG")

    pos = 8
    compressed = bytearray()
    palette = None
    width = height = bit_depth = color_type = None
    while pos < len(data):
        length = struct.unpack_from(">I", data, pos)[0]
        kind = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        if kind == b"IHDR":
            width, height, bit_depth, color_type = struct.unpack_from(">IIBB", chunk)
        elif kind == b"PLTE":
            palette = chunk
        elif kind == b"IDAT":
            compressed.extend(chunk)
        elif kind == b"IEND":
            break
        pos += length + 12

    if (width, height, bit_depth, color_type) != (WIDTH, HEIGHT, 4, 3):
        raise ValueError("Field Guide background must be 240x160, 4-bit indexed PNG")
    if palette is None or len(palette) != 16 * 3:
        raise ValueError("Field Guide background must have exactly 16 palette colors")

    row_bytes = WIDTH // 2
    packed = zlib.decompress(compressed)
    rows = []
    previous = bytearray(row_bytes)
    offset = 0
    for _ in range(HEIGHT):
        filter_type = packed[offset]
        offset += 1
        row = bytearray(packed[offset:offset + row_bytes])
        offset += row_bytes

        for i in range(row_bytes):
            left = row[i - 1] if i else 0
            above = previous[i]
            upper_left = previous[i - 1] if i else 0
            if filter_type == 1:
                row[i] = (row[i] + left) & 0xFF
            elif filter_type == 2:
                row[i] = (row[i] + above) & 0xFF
            elif filter_type == 3:
                row[i] = (row[i] + ((left + above) >> 1)) & 0xFF
            elif filter_type == 4:
                row[i] = (row[i] + paeth(left, above, upper_left)) & 0xFF
            elif filter_type != 0:
                raise ValueError(f"Unsupported PNG filter type: {filter_type}")

        pixels = bytearray(WIDTH)
        for i, value in enumerate(row):
            pixels[i * 2] = value >> 4
            pixels[i * 2 + 1] = value & 0x0F
        rows.append(pixels)
        previous = row

    return palette, rows


def build_assets(rows):
    tile_ids = {}
    tiles = []
    tilemap = bytearray(MAP_WIDTH * MAP_HEIGHT * 2)

    for tile_y in range(HEIGHT // TILE_SIZE):
        for tile_x in range(WIDTH // TILE_SIZE):
            pixels = bytes(
                rows[tile_y * TILE_SIZE + y][tile_x * TILE_SIZE + x]
                for y in range(TILE_SIZE)
                for x in range(TILE_SIZE)
            )
            tile_id = tile_ids.get(pixels)
            if tile_id is None:
                tile_id = len(tiles)
                tile_ids[pixels] = tile_id
                tiles.append(pixels)

            entry = tile_id | (PALETTE_SLOT << 12)
            map_offset = (tile_y * MAP_WIDTH + tile_x) * 2
            tilemap[map_offset:map_offset + 2] = struct.pack("<H", entry)

    if len(tiles) > 512:
        raise ValueError(f"Background uses {len(tiles)} tiles; maximum is 512")

    tile_data = bytearray()
    for tile in tiles:
        for y in range(TILE_SIZE):
            for x in range(0, TILE_SIZE, 2):
                tile_data.append(tile[y * TILE_SIZE + x] | (tile[y * TILE_SIZE + x + 1] << 4))

    return bytes(tile_data), bytes(tilemap)


def convert_palette(palette):
    result = bytearray()
    for i in range(0, len(palette), 3):
        red, green, blue = palette[i:i + 3]
        color = (red >> 3) | ((green >> 3) << 5) | ((blue >> 3) << 10)
        result.extend(struct.pack("<H", color))
    return bytes(result)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("asset", choices=("tiles", "palette", "tilemap"))
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    palette, rows = read_indexed_png(args.source)
    tile_data, tilemap = build_assets(rows)
    if args.asset == "tiles":
        args.output.write_bytes(tile_data)
        print(f"Generated {len(tile_data) // 32} unique tiles")
    elif args.asset == "palette":
        args.output.write_bytes(convert_palette(palette))
    else:
        args.output.write_bytes(tilemap)


if __name__ == "__main__":
    main()
