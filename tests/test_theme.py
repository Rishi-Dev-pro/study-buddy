from PySide6.QtGui import QColor

from dayflow.ui.theme import FAMILIES, design_tokens


def luminance(color):
    channels = QColor(color).getRgbF()[:3]
    linear = [value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4 for value in channels]
    return sum(value * coefficient for value, coefficient in zip(linear, (0.2126, 0.7152, 0.0722)))


def contrast(first, second):
    low, high = sorted((luminance(first), luminance(second)))
    return (high + 0.05) / (low + 0.05)


def test_every_palette_has_readable_primary_controls_and_gradient_text():
    assert len(FAMILIES) == 6
    for family in FAMILIES:
        for mode in ("Light", "Dark"):
            tokens = design_tokens(mode, family)
            for foreground, background in (
                ("on_accent", "accent"), ("accent", "selected"), ("text_secondary", "surface"),
                ("hero_secondary", "accent_gradient_start"), ("hero_secondary", "accent_gradient_end"),
            ):
                assert contrast(tokens[foreground], tokens[background]) >= 4.5, (family, mode, foreground, background)
