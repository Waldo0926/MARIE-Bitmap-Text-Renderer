import unittest
from pathlib import Path

from scripts.generate_font_data import generate_font_lines
from src.reference_renderer import framebuffer_addresses, load_glyphs, normalise_text, render_text

ROOT = Path(__file__).resolve().parents[1]


class RendererTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.glyphs = load_glyphs(ROOT / "font/glyphs.json")

    def test_font_has_full_alphabet(self):
        self.assertEqual(set(self.glyphs), set("ABCDEFGHIJKLMNOPQRSTUVWXYZ"))

    def test_normalisation(self):
        self.assertEqual(normalise_text("He11o, world!"), "HEOWORLD")

    def test_frame_is_16_by_16(self):
        frame = render_text("HELLO", self.glyphs)
        self.assertEqual(len(frame), 16)
        self.assertTrue(all(len(row) == 16 for row in frame))

    def test_text_is_limited_to_six_slots(self):
        frame_a = render_text("ABCDEF", self.glyphs)
        frame_b = render_text("ABCDEFGH", self.glyphs)
        self.assertEqual(frame_a, frame_b)

    def test_address_mapping_covers_display_memory(self):
        addresses = framebuffer_addresses(render_text("A", self.glyphs))
        self.assertEqual(min(addresses), 0x0F00)
        self.assertEqual(max(addresses), 0x0FFF)
        self.assertEqual(len(addresses), 256)

    def test_font_generator_emits_32_words_per_glyph_matching_renderer(self):
        lines = generate_font_lines(self.glyphs)
        data_lines = [line for line in lines if not line.startswith("/")]
        self.assertEqual(len(data_lines), len(self.glyphs) * 32)

        blocks = {}
        current = None
        for line in data_lines:
            if line.startswith("Glyph"):
                current, word = line.split(", ", 1)
                blocks[current] = [word.strip()]
            else:
                blocks[current].append(line.strip())

        self.assertEqual(len(blocks), 26)
        for label, words in blocks.items():
            self.assertEqual(len(words), 32, f"{label} should contain 32 words")

        renderer_lines = (ROOT / "assembly/renderer.mas").read_text(encoding="utf-8").splitlines()
        start = next(i for i, line in enumerate(renderer_lines) if line.startswith("GlyphH,"))
        renderer_h = [renderer_lines[start].split(", ", 1)[1].strip()]
        renderer_h.extend(line.strip() for line in renderer_lines[start + 1 : start + 32])
        self.assertEqual(blocks["GlyphH"], renderer_h)


if __name__ == "__main__":
    unittest.main()
