from __future__ import annotations

import argparse
from pathlib import Path


def remove_top_level_block(text: str, marker: str, prefixes: tuple[str, ...]) -> str:
    marker_index = text.index(marker)
    starts = [text.rfind(f"\n\t({prefix}", 0, marker_index) for prefix in prefixes]
    start = max(starts)
    if start < 0:
        raise RuntimeError(f"Could not locate enclosing block for {marker}")

    depth = 0
    in_string = False
    escaped = False
    end = None
    for index in range(start + 2, len(text)):
        character = text[index]
        if in_string:
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == '"':
                in_string = False
            continue
        if character == '"':
            in_string = True
        elif character == "(":
            depth += 1
        elif character == ")":
            depth -= 1
            if depth == 0:
                end = index + 1
                break
    if end is None:
        raise RuntimeError(f"Unbalanced schematic block for {marker}")
    return text[:start] + text[end:]


def replace_label_name(text: str, uuid: str, name: str) -> str:
    index = text.index(uuid)
    start = text.rfind('\n\t(label "', 0, index)
    name_start = text.index('"', start + len('\n\t(label ')) + 1
    name_end = text.index('"', name_start)
    return text[:name_start] + name + text[name_end:]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    text = args.source.read_text(encoding="utf-8")
    marker = '(property "Reference" "JP5")'
    print(f"Source: {args.source}")
    print(f"Markers before: {text.count(marker)}")
    text = replace_label_name(
        text, "ce34f1fa-096e-4f7c-874a-9620920940e8", "+3V3_ESP"
    )
    text = replace_label_name(
        text, "dbebe4b7-491d-4925-8264-538e2ee32b94", "+3V3_ESP"
    )
    while marker in text:
        text = remove_top_level_block(text, marker, ("symbol",))
    label_uuid = "aa601b09-4c80-4791-bbc5-2acf54a4d9a0"
    if label_uuid in text:
        text = remove_top_level_block(text, label_uuid, ("label",))

    if marker in text or "ESP_VCC" in text:
        raise RuntimeError("JP5 or ESP_VCC remains after transformation")
    print(f"Markers after transformation: {text.count(marker)}")
    print(f"Output: {args.output}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(text, encoding="utf-8")
    print(f"Markers after save: {args.output.read_text(encoding='utf-8').count(marker)}")


if __name__ == "__main__":
    main()
