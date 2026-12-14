# Changelog

## 1.0.0 - 2026-12-13 (first release of this fork, based on version 0.20)

### Added
- `station_type` option (`vue` or `pro`, default `pro`, the behaviour of earlier versions). Vantage Vue owners set `station_type = vue`.
- `use_wind_fraction` option (default `False`, the behaviour of earlier versions): when `True`, wind speed includes the 1/16 mph fraction sent by newer ISS transmitters. The fraction is in the low nibble of byte 5, or in the high nibble of byte 4 for gust (type 9) messages.
- `store_packet_gust` option (default `False`): store the 10-minute packet gust as `windGust`, in whole mph. `windGust` is added to the default sensor map. See lheijst/weewx-rtldavis issue #25.
- `reject_impossible_types` option (default `True`): drop ISS packets whose message type is not in the Davis protocol or that the station type never sends (`vue`: 4 and 6; `pro`: 2 and 7). Rejected packets are logged. The filter applies only to the ISS channel.
- Rain counter guard: a decrease of the 7-bit rain counter of fewer than 100 counts is treated as a corrupt packet, not as a wrap. The packet is ignored; if the same lower value is seen three times in a row it becomes the new reference. A genuine wrap (a decrease of 100 or more) still adds 128 counts.

### Changed
- With `station_type = vue`, the Vantage Vue wind direction is decoded as a 9-bit angle, `((byte2 << 1) | ((byte4 >> 1) & 1)) * 360 / 512`. The old formula, `byte2 * 1.40625 + 0.3`, matched the WeatherLink console on 190 of 258 test samples; the new one matched 257.

### Fixed
- Wind speed and direction were dropped whenever the raw direction byte was exactly 0 or 255.
- A corrupt packet that passed the CRC check could make the rain counter appear to wrap and add 128 tips (25.6 mm with a 0.2 mm bucket) to one archive record.
- Python 3: `Thread.setDaemon` and `setName` replaced with the `daemon` and `name` attributes; the end-of-input marker of the pipe reader is now `b''`; regular expressions are raw strings.

### Known limitations
- A genuine ISS packet with the low-battery flag set is ignored, because the packet pattern only accepts a first byte with the flag clear.
- A corrupt packet that happens to have a valid message type is not caught by the type filter. The off-schedule and same-block filters in [dciarniello/rtldavis](https://github.com/dciarniello/rtldavis) catch most of those.
- A corrupt increase of the rain counter is not caught by the driver; the same-block filter in the program covers it.

## Earlier versions (from the changelog of lheijst/weewx-rtldavis)

The original changelog stops at 0.17; the driver itself says version 0.20, with no entries for 0.18 to 0.20.

### 0.17 - 05 Jun 2020
- added units for frequency tags

### 0.16 - 11 May 2020
- added new-style weewx logging with fallback to old-style logging
- changed the storage of frequency errors per transmitter (for EU systems only) with fallback for use with rtldavis versions v12 and earlier
- added the handling of New Zealand stations via parameter `-tf NZ`

### 0.11 - 05 Apr 2019
- fixed: `self.rain_per_tip` is now 0.254 inch for bucket_type 0; thanks to Paul Anderson for detecting this bug
- cleaned up coding
- removed parameters `log_unknown_sensors` and `log_unmapped_sensors`
- added parameter `save_pct_good_per_transmitter`; default is False
- saving frequency errors of first 5 frequencies now limited to EU band
- pct_good of transmitter 1 is not saved when we have only one transmitter because pct_good_0 is the same as pct_good_all
- the mapping of pct_good per channel is now controlled by the DEFAULT_SENSOR_MAP. Note: the mapping of pct_good_all remains hardcoded mapped to rxCheckPercent
- added debug logging for raw humidity data; default: no logging

### 0.10 - 26 Mar 2019
- converted for use with both python 2 and python 3

### 0.9 - 16 Mar 2019
- initial release
