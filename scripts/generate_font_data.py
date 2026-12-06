from pathlib import Path

from src.reference_renderer import load_glyphs

ROOT = Path(__file__).resolve().parents[1]


def generate_font_lines(glyphs: dict[str, list[str]]) -> list[str]:
    lines = ["/ Generated 4x8 bitmap font data. 0000=background, F00F=foreground."]
    for letter in sorted(glyphs):
        pixels = ["F00F" if bit == "1" else "0000" for row in glyphs[letter] for bit in row]
        lines.append(f"Glyph{letter}, HEX {pixels[0]}")
        for word in pixels[1:]:
            lines.append(f"        HEX {word}")
    return lines


def main() -> None:
    glyphs = load_glyphs(ROOT / "font/glyphs.json")
    lines = generate_font_lines(glyphs)
    (ROOT / "assembly/generated_font_data.mas").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("generated assembly/generated_font_data.mas")


if __name__ == "__main__":
    main()
