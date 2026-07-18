"""Butterworth band-pass filter design and application."""

from __future__ import annotations

from typing import Tuple

import numpy as np
from scipy import signal


def design_bandpass(
    lowcut: float,
    highcut: float,
    sample_rate: float,
    order: int = 4,
) -> Tuple[np.ndarray, np.ndarray]:
    """Design a digital Butterworth band-pass filter.

    Args:
        lowcut: Lower cutoff frequency in Hz (passband starts here).
        highcut: Upper cutoff frequency in Hz (passband ends here).
        sample_rate: Sampling rate in Hz.
        order: Filter order (higher = steeper roll-off).

    Returns:
        Tuple of (b, a) filter coefficients for ``scipy.signal.lfilter``.

    Raises:
        ValueError: If cutoffs are invalid relative to Nyquist or each other.
    """
    nyquist = 0.5 * sample_rate
    if lowcut <= 0 or highcut <= 0:
        raise ValueError("Cutoff frequencies must be positive.")
    if lowcut >= highcut:
        raise ValueError("lowcut must be strictly less than highcut.")
    if highcut >= nyquist:
        raise ValueError(
            f"highcut ({highcut} Hz) must be below Nyquist ({nyquist} Hz)."
        )
    if order < 1:
        raise ValueError("order must be >= 1.")

    normal_low = lowcut / nyquist
    normal_high = highcut / nyquist
    return signal.butter(order, [normal_low, normal_high], btype="band")


def apply_bandpass(
    data: np.ndarray,
    lowcut: float,
    highcut: float,
    sample_rate: float,
    order: int = 4,
    zero_phase: bool = True,
) -> np.ndarray:
    """Apply a Butterworth band-pass filter to a 1-D signal.

    Args:
        data: Input samples.
        lowcut: Lower cutoff frequency in Hz.
        highcut: Upper cutoff frequency in Hz.
        sample_rate: Sampling rate in Hz.
        order: Filter order.
        zero_phase: If True, use ``filtfilt`` (no phase distortion).
            If False, use causal ``lfilter``.

    Returns:
        Filtered signal with the same shape as ``data``.
    """
    x = np.asarray(data, dtype=float)
    if x.ndim != 1:
        raise ValueError("data must be a 1-D array.")

    b, a = design_bandpass(lowcut, highcut, sample_rate, order=order)
    if zero_phase:
        return signal.filtfilt(b, a, x)
    return signal.lfilter(b, a, x)


def frequency_response(
    lowcut: float,
    highcut: float,
    sample_rate: float,
    order: int = 4,
    n_freqs: int = 1024,
) -> Tuple[np.ndarray, np.ndarray]:
    """Compute the magnitude frequency response of the band-pass filter.

    Returns:
        Tuple of (frequencies_hz, magnitude_linear).
    """
    b, a = design_bandpass(lowcut, highcut, sample_rate, order=order)
    w, h = signal.freqz(b, a, worN=n_freqs, fs=sample_rate)
    return w, np.abs(h)
