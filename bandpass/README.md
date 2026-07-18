# Band-pass filter

Butterworth band-pass filter utilities for 1-D signals.

## Quick start

```bash
pip install -r requirements-bandpass.txt
python -m bandpass.demo
pytest bandpass/test_filter.py -q
```

## API

```python
from bandpass import apply_bandpass

filtered = apply_bandpass(
    data,
    lowcut=30.0,      # Hz
    highcut=80.0,     # Hz
    sample_rate=1000.0,
    order=4,
)
```

`apply_bandpass` uses zero-phase filtering (`filtfilt`) by default so the output is not delayed relative to the input.

The demo writes `deliverables/bandpass_demo.png`, showing time-domain, spectrum, and frequency-response plots for a multi-tone test signal (10 Hz + 50 Hz + 200 Hz) with a 30–80 Hz passband.
