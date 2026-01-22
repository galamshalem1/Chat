from typing import Tuple


def split_cmd(line: str) -> Tuple[str, str]:
    parts = line.split(" ", 1)
    cmd = parts[0].upper().strip()
    arg = parts[1] if len(parts) > 1 else ""
    return cmd, arg


def encode_line(text: str) -> bytes:
    return (text + "\n").encode("utf-8")
