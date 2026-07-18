#!/usr/bin/env python3
"""Demonstrate a Butterworth band-pass filter on a multi-tone signal."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from bandpass import apply_bandpass, frequency_response

# Filter passband: keep the 50 Hz tone, reject 10 Hz and 200 Hz.
SAMPLE_RATE = 1000.0  # Hz
DURATION = 1.0  # seconds
LOWCUT = 30.0  # Hz
HIGHCUT = 80.0  # Hz
ORDER = 4

TONES = (
    (10.0, 1.0),   # low frequency — should be attenuated
    (50.0, 1.0),   # in-band — should pass
    (200.0, 1.0),  # high frequency — should be attenuated
)


def synthesize_signal(sample_rate: float, duration: float) -> tuple[np.ndarray, np.ndarray]:
    t = np.arange(0.0, duration, 1.0 / sample_rate)
    signal = np.zeros_like(t)
    for freq, amp in TONES:
        signal += amp * np.sin(2.0 * np.pi * freq * t)
    # Mild broadband noise
    rng = np.random.default_rng(42)
    signal += 0.15 * rng.standard_normal(t.size)
    return t, signal


def plot_demo(output_path: Path) -> None:
    t, raw = synthesize_signal(SAMPLE_RATE, DURATION)
    filtered = apply_bandpass(raw, LOWCUT, HIGHCUT, SAMPLE_RATE, order=ORDER)

    freqs, mag = frequency_response(LOWCUT, HIGHCUT, SAMPLE_RATE, order=ORDER)

    # Spectrum via FFT (positive frequencies)
    n = raw.size
    freq_axis = np.fft.rfftfreq(n, d=1.0 / SAMPLE_RATE)
    raw_spec = np.abs(np.fft.rfft(raw)) / n
    filt_spec = np.abs(np.fft.rfft(filtered)) / n

    fig, axes = plt.subplots(3, 1, figsize=(10, 9), constrained_layout=True)
    fig.suptitle(
        f"Butterworth band-pass ({LOWCUT:.0f}–{HIGHCUT:.0f} Hz, order {ORDER})",
        fontsize=14,
    )

    # Time domain (first 200 ms for clarity)
    window = t <= 0.2
    axes[0].plot(t[window], raw[window], color="#5b6b7a", alpha=0.7, label="Input")
    axes[0].plot(t[window], filtered[window], color="#0b6e4f", linewidth=1.6, label="Filtered")
    axes[0].set_xlabel("Time (s)")
    axes[0].set_ylabel("Amplitude")
    axes[0].set_title("Time domain (first 0.2 s)")
    axes[0].legend(loc="upper right")
    axes[0].grid(True, alpha=0.3)

    # Spectrum
    axes[1].plot(freq_axis, raw_spec, color="#5b6b7a", alpha=0.7, label="Input")
    axes[1].plot(freq_axis, filt_spec, color="#0b6e4f", linewidth=1.6, label="Filtered")
    axes[1].axvspan(LOWCUT, HIGHCUT, color="#0b6e4f", alpha=0.12, label="Passband")
    axes[1].set_xlim(0, 250)
    axes[1].set_xlabel("Frequency (Hz)")
    axes[1].set_ylabel("|FFT|")
    axes[1].set_title("Spectrum — 50 Hz tone retained; 10 Hz and 200 Hz rejected")
    axes[1].legend(loc="upper right")
    axes[1].grid(True, alpha=0.3)

    # Filter magnitude response
    axes[2].semilogy(freqs, np.maximum(mag, 1e-6), color="#1d3557", linewidth=1.8)
    axes[2].axvspan(LOWCUT, HIGHCUT, color="#0b6e4f", alpha=0.12)
    axes[2].axhline(1.0 / np.sqrt(2), color="#c1121f", linestyle="--", linewidth=1, label="-3 dB")
    axes[2].set_xlim(0, 250)
    axes[2].set_ylim(1e-4, 2)
    axes[2].set_xlabel("Frequency (Hz)")
    axes[2].set_ylabel("|H(f)|")
    axes[2].set_title("Filter frequency response")
    axes[2].legend(loc="upper right")
    axes[2].grid(True, which="both", alpha=0.3)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    print(f"Wrote {output_path}")


def main() -> None:
    out = Path(__file__).resolve().parent.parent / "deliverables" / "bandpass_demo.png"
    plot_demo(out)


if __name__ == "__main__":
    main()
