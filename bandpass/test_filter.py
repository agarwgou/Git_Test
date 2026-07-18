"""Tests for the Butterworth band-pass filter."""

from __future__ import annotations

import numpy as np
import pytest

from bandpass import apply_bandpass, design_bandpass, frequency_response


SAMPLE_RATE = 1000.0


def _tone(freq: float, duration: float = 1.0) -> np.ndarray:
    t = np.arange(0.0, duration, 1.0 / SAMPLE_RATE)
    return np.sin(2.0 * np.pi * freq * t)


def test_design_returns_coefficients():
    b, a = design_bandpass(30.0, 80.0, SAMPLE_RATE, order=4)
    assert b.ndim == 1 and a.ndim == 1
    assert len(b) > 1 and len(a) > 1


def test_rejects_invalid_cutoffs():
    with pytest.raises(ValueError):
        design_bandpass(80.0, 30.0, SAMPLE_RATE)
    with pytest.raises(ValueError):
        design_bandpass(30.0, 600.0, SAMPLE_RATE)  # above Nyquist
    with pytest.raises(ValueError):
        design_bandpass(-1.0, 80.0, SAMPLE_RATE)


def test_passband_preserves_inband_tone():
    """A 50 Hz tone in a 30–80 Hz passband should keep most of its energy."""
    x = _tone(50.0)
    y = apply_bandpass(x, 30.0, 80.0, SAMPLE_RATE, order=4)
    # Skip transient edges from filtfilt
    mid = slice(100, -100)
    ratio = np.std(y[mid]) / np.std(x[mid])
    assert 0.7 < ratio < 1.3


def test_stopband_attenuates_out_of_band():
    """A 200 Hz tone should be strongly attenuated by a 30–80 Hz band-pass."""
    x = _tone(200.0)
    y = apply_bandpass(x, 30.0, 80.0, SAMPLE_RATE, order=4)
    mid = slice(100, -100)
    ratio = np.std(y[mid]) / np.std(x[mid])
    assert ratio < 0.05


def test_frequency_response_peaks_in_passband():
    freqs, mag = frequency_response(30.0, 80.0, SAMPLE_RATE, order=4)
    passband = (freqs >= 40.0) & (freqs <= 70.0)
    stop_low = freqs < 15.0
    stop_high = freqs > 150.0
    assert mag[passband].mean() > 0.7
    assert mag[stop_low].mean() < 0.1
    assert mag[stop_high].mean() < 0.1


def test_requires_1d_input():
    with pytest.raises(ValueError):
        apply_bandpass(np.zeros((10, 2)), 30.0, 80.0, SAMPLE_RATE)
