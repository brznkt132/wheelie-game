"""Tests for photo-derived, independently animated bike layers."""

from game.bike_assets import BikeAssets


def test_reference_image_is_split_into_separate_components():
    assets = BikeAssets()
    expected = {
        "body",
        "rear_wheel",
        "front_wheel",
        "fork_upper",
        "fork_lower",
        "front_fender",
        "rear_fender",
    }
    assert set(assets.layers) == expected
    assert assets["body"].surface.get_width() > 0
    assert assets["rear_wheel"].surface.get_height() > 0
    assert assets["front_fender"].offset[0] > assets["rear_fender"].offset[0]
