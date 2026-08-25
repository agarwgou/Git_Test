#!/usr/bin/env python3
"""Count Sequence (board game) runs of length >= 5.

Directions counted: left→right, top→bottom, and both diagonals
(down-right and down-left). Corner FREE spaces count for either color.
"""

from __future__ import annotations

# Board from the photo (rows top→bottom, cols left→right).
# G = green, R = red, E = empty, F = free corner (wild).
BOARD = [
    list("FGGRRRRRRF"),
    list("GGGGRGRRGG"),
    list("RRGGGRRRRR"),
    list("GRRRRRRGRR"),
    list("RGRGGGRGRR"),
    list("GGRRGGGGER"),
    list("GGGRRGGRRR"),
    list("RGRRRGGRRR"),
    list("GGGRGGRRGE"),
    list("FRGGGRRRRF"),
]

N = 10
DIRS = (
    (0, 1, "horizontal"),
    (1, 0, "vertical"),
    (1, 1, "diagonal ↘"),
    (1, -1, "diagonal ↙"),
)


def matches(cell: str, color: str) -> bool:
    return cell == color or cell == "F"


def find_sequences(color: str) -> list[tuple[str, int, list[tuple[int, int]]]]:
    found: list[tuple[str, int, list[tuple[int, int]]]] = []
    for dr, dc, name in DIRS:
        for r in range(N):
            for c in range(N):
                pr, pc = r - dr, c - dc
                if 0 <= pr < N and 0 <= pc < N and matches(BOARD[pr][pc], color):
                    continue  # not the start of a maximal run

                length = 0
                rr, cc = r, c
                cells: list[tuple[int, int]] = []
                while 0 <= rr < N and 0 <= cc < N and matches(BOARD[rr][cc], color):
                    cells.append((rr + 1, cc + 1))  # 1-based for display
                    length += 1
                    rr += dr
                    cc += dc

                if length >= 5:
                    found.append((name, length, cells))
    return found


def main() -> None:
    green = find_sequences("G")
    red = find_sequences("R")

    print(f"Green sequences (>=5): {len(green)}")
    for i, (name, length, cells) in enumerate(green, 1):
        print(f"  {i}. {name} len={length} {cells}")

    print(f"Red sequences (>=5): {len(red)}")
    for i, (name, length, cells) in enumerate(red, 1):
        print(f"  {i}. {name} len={length} {cells}")

    print(f"\nTOTAL: {len(green) + len(red)}")


if __name__ == "__main__":
    main()
