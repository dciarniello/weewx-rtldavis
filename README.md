# weewx-rtldavis

Copyright 2019 Matthew Wall and Luc Heijst. Distributed under the terms of the GPLv3.

This is a driver for weewx that captures data from software-defined radio using the rtldavis software.

## About this fork

This is a fork of [lheijst/weewx-rtldavis](https://github.com/lheijst/weewx-rtldavis), the weewx driver for the [rtldavis](https://github.com/dciarniello/rtldavis) receiver program. It is meant to be used with [dciarniello/rtldavis](https://github.com/dciarniello/rtldavis), which adds two filters against corrupt packets; the driver also works with lheijst's version of the program, but then the filters in the program are missing.

The changes are listed in [CHANGELOG.md](CHANGELOG.md). In short:

- **Vantage Vue wind direction** (with `station_type = vue`) is decoded as a 9-bit angle (360/512 degrees per step). It matched the WeatherLink console on 257 of 258 test samples.
- **Wind speed** can (with `use_wind_fraction = True`) include the 1/16 mph fraction that newer ISS transmitters send, so weewx shows the same 0.1 mph values as the console.
- **Corrupt packets are rejected.** Radio noise occasionally produces a packet that passes the CRC check and carries the right transmitter ID. The driver now drops packets whose message type the station does not send (a Vue has no UV or solar radiation sensor), and it no longer counts a small decrease of the rain counter as a wrap, which used to add 25.6 mm of rain.
- **Wind speed and direction** were dropped whenever the raw direction byte was exactly 0 or 255; that is fixed.
- **Python 3** fixes.

### New options

These go in the `[Rtldavis]` section of `weewx.conf`. All are optional.

| Option | Default | Meaning |
| --- | --- | --- |
| `station_type` | `pro` | `vue` for a Vantage Vue, `pro` for a Vantage Pro or Pro2. Decides how the wind direction is decoded and which message types are rejected (see `reject_impossible_types`). |
| `use_wind_fraction` | `False` | `True`: wind speed = speed byte + 1/16 mph fraction, as the WeatherLink console shows it (needs a newer ISS transmitter; older ones do not send the fraction). `False`: the whole-mph speed with wind error correction, as in earlier versions of the driver. |
| `store_packet_gust` | `False` | Store the 10-minute gust from the gust packets as `windGust` (whole mph). `False` leaves `windGust` to weewx, which takes the highest `windSpeed` in each archive interval. |
| `reject_impossible_types` | `True` | Drop ISS packets whose message type is not in the [Davis protocol](https://github.com/dekay/DavisRFM69/wiki/Message-Protocol), or that the station type never sends: type 4 (UV) and 6 (solar radiation) for `vue`; type 2 (supercap voltage) and 7 (solar cell output) for `pro`. Rejected packets are logged. Packets from other channels are never filtered. |

**Vantage Vue owners must set `station_type = vue`.** The default is `pro`, which keeps the behaviour of earlier versions of the driver. Without `station_type = vue` a Vue's wind direction is decoded with the Pro formula, and its supercap and solar cell packets (types 2 and 7) are dropped.

### Voltages and battery

The driver reports the supercap voltage (message type 2, Vue only) as `supplyVoltage`, the solar cell output (type 7, Vue only) as `referenceVoltage`, and the battery-low flag as `txBatteryStatus`. They are stored only if your archive schema has those columns. The scaling (raw value / 300) is the one the driver always used; the Davis protocol wiki gives raw / 100 for the supercap, and it is not established which is right.

### Known limitation

A genuine ISS packet with the low-battery flag set (bit 3 of the first byte) is ignored by the driver, because its packet pattern only accepts a first byte with that bit clear. None of the genuine packets in the test logs had the flag set.

## Hardware

Tested with the Realtek RTL2838UHIDIR. Should work with any software-defined radio that is compatible with the rtl-sdr software.

Output from Davis Vantage Pro and Davis Vantage Vue stations is supported. The driver supports currently the US and EU hop-frequencies.

## Installation

1. Install the prerequisites.

   1. Install weewx: <http://weewx.com/docs.html>
   2. Install Go 1.18 or newer. Check with `go version`. The `golang` package of an older distribution may be too old; if so, install a current release from <https://go.dev/dl/>.

2. Download the driver.

   ```
   wget -O weewx-rtldavis-master.zip https://github.com/dciarniello/weewx-rtldavis/archive/master.zip
   ```

3. Install the driver.

   ```
   sudo wee_extension --install weewx-rtldavis-master.zip
   ```

   On weewx 5 use `sudo weectl extension install weewx-rtldavis-master.zip`.

4. Configure the weewx driver.

   ```
   sudo wee_config --reconfigure --driver=user.rtldavis --no-prompt
   ```

   On weewx 5 use `sudo weectl station reconfigure --driver=user.rtldavis --no-prompt`.

5. Compile the rtldavis program (see below).

6. Test the rtldavis executable stand-alone (see below).

7. Run the driver directly to identify the packets you want to capture.

   ```
   cd /home/weewx
   sudo PYTHONPATH=bin python bin/user/rtldavis.py --cmd="/usr/local/bin/rtldavis"
   ```

8. Modify the `[Rtldavis]` section of `weewx.conf` using a text editor.

   - Check the `DEFAULT_SENSOR_MAP` in `rtldavis.py` for the extra `freqError0` to `freqError4` data you want to store in the database (or not).
   - Also check routine `new_archive_record(self, event)` in `rtldavis.py` for the extra `pct_good_1` to `pct_good_4` data you want to store in the database.
   - Possibly modify the `cmd` parameter.
   - If you have a Vantage Vue, set `station_type = vue` (see above).

9. Start weewx.

   ```
   sudo /etc/init.d/weewx start
   ```

## How to compile the rtldavis program

The program is in a separate repository, [dciarniello/rtldavis](https://github.com/dciarniello/rtldavis). It builds as a Go module, so no GOPATH setup is needed:

```
git clone https://github.com/dciarniello/rtldavis.git
cd rtldavis
go build
sudo install -m 755 rtldavis /usr/local/bin/rtldavis
```

Go downloads the libraries it needs the first time you build. Repeat `go build` when the sources have changed. The executable is `/usr/local/bin/rtldavis`. See the README of that repository for the udev rules and the librtlsdr library that the program needs.

## Test the rtldavis executable stand-alone

Run:

```
rtldavis
```

Options:

```
-tr [transceivers]
    [transceivers] is a combination-code of 1 to more Davis Vantage stations,
    where: receiver 1=1, 2=2, 3=4, 4=8, 5=16, 6=32, 7=64, 8=128
    Example: With three transceivers RSS:1, Wind:2 and Leaf-Soil:3 the value of
    transceivers will be 1 + 2 + 4 = 7
-tf [transmitter-frequencies]
    valid options are: EU or US; EU is default.
-ex [extra loop_period in ms]
    When more than one sensors are read, the number of time-outs sometimes can
    reduces with a longer loop_period. A value of 200 is OK.
    Note: when the value of ex is too big, also time-outs will occur, so
    try the ex setting in small steps (of 50 ms).
-maxmissed [max missed-packets-in-a-row before new init]
    Normally set this to 4. Default is 51.
-maxdev [max deviation in ms of a message from its expected arrival time]
    Messages that arrive at another moment are corrupt and are ignored.
    Default is 50; 0 accepts every message.
```

The rtldavis README lists all options (`-fc`, `-ppm`, `-u` and the others).

The following options of the original rtldavis package are not in use anymore:

```
-v [extra verbose logging to stderr]
    This option is removed
-id [transceiver]
    This option is overruled by the -tr option.
```

Example: `rtldavis -tf US -tr 3`

The options below are used to search an unknown frequency band for hop frequencies. For Australia (AU) and New Zealand (NZ) these frequencies are not known yet (2019-03-16). They can be scanned with the following commands:

```
AU: rtldavis -startfreq 918000000 -endfreq 926000000 -stepfreq 20000
NZ: rtldavis -startfreq 921000000 -endfreq 928000000 -stepfreq 20000
```

WARNING: with a stepfreq size of 20kHz the scanning will take about 48 hours!

## How to run the driver directly

Run the driver directly for testing and diagnostics. For example, if weewx was installed using setup.py:

```
cd /home/weewx
sudo PYTHONPATH=bin python bin/user/rtldavis.py --help
```

If weewx was installed from deb or rpm:

```
sudo PYTHONPATH=/usr/share/weewx python /usr/share/weewx/user/rtldavis.py --help
```

## Configuration

Use the `[Rtldavis]` section of the weewx configuration file (nominally `weewx.conf`) to adjust the driver configuration.

The default configuration uses this command:

    /usr/local/bin/rtldavis

Note: the `-tf` and `-tr` options are added automatically to the command with the options below.

```
[Rtldavis]
    # This section is for the rtldavis sdr-rtl USB receiver.
    cmd = /usr/local/bin/rtldavis -ex 200 -maxmissed 4

    # Radio frequency to use between USB transceiver and console: US or EU
    # US uses 915 MHz, EU uses 868.3 MHz.  Default is EU.
    transceiver_frequency = EU

    # Used channels: 0=not present, 1-8)
    # The channel of the Vantage Vue ISS or Vantage Pro or Pro2 ISS
    iss_channel = 1
    # The values below only apply for Vantage Pro or Pro2
    anemometer_channel = 0
    leaf_soil_channel = 0
    temp_hum_1_channel = 0
    temp_hum_2_channel = 0
    # rain bucket type (0: 0.01 inch, 1: 0.2 mm)
    rain_bucket_type = 1

    # The type of ISS anemometer, which decides how the wind direction is
    # decoded: vue (Vantage Vue) or pro (Vantage Pro or Pro2). Default is pro;
    # set vue for a Vantage Vue.
    station_type = pro

    # Wind speed: True = speed byte plus the 1/16 mph fraction that newer ISS
    # transmitters send (this is what the WeatherLink console displays);
    # False = whole mph with the old wind error correction. Default is False.
    use_wind_fraction = False

    # Store the 10-minute gust from the gust packets as windGust (whole mph).
    # False leaves windGust to weewx, which takes the highest windSpeed in
    # each archive interval. Default is False.
    store_packet_gust = False

    # Drop packets from the ISS whose message type is not in the Davis protocol
    # or that the station type never sends (vue: 4 UV and 6 solar radiation;
    # pro: 2 supercap and 7 solar cell output). They must be corrupt packets
    # that happened to pass the CRC check. Default is True.
    reject_impossible_types = True

    # Print debug messages
    #  0=no logging; 1=minimum logging; 2=normal logging; 3=detailed logging
    debug_parse = 0    # 0
    debug_rain = 0     # 0
    debug_rtld = 0     # rtldavis logging: 1=inf; 2=(1)+data+chan; 3=(2)+pkt

    log_unknown_sensors = True
    log_unmapped_sensors = True

    # The driver to use:
    driver = user.rtldavis
```

By default the logging options are False.

## How to diagnose problems

First try running the rtldavis application to be sure that it works properly:

```
rtldavis
```

Be sure that you are capturing data from the sensors you care about. To do this, you might want to experiment with some of the options to rtldavis.

Once that is working, run the driver directly to be sure that it is collecting data from the rtldavis application.

```
cd /home/weewx
sudo PYTHONPATH=bin python bin/user/rtldavis.py
```

In the weewx configuration file, enter the Rtldavis options (if necessary). Then run weewx directly in one shell while you monitor the weewx log in a separate shell:

```
# shell 1
cd /home/weewx
sudo ./bin/weewxd weewx.conf

# shell 2
tail -f /var/log/syslog
```

At this point, you should see data from your sensors in the weewx LOOP and REC output. If not, check the log file. Use the logging options in the `[Rtldavis]` section of the weewx configuration file to help figure out which sensors are captured, recognized, and parsed.

Once you are satisfied with the output when running weewx directly, run weewx as a daemon and configure an rc script or systemd to run weewx at system startup.

```
sudo /etc/init.d/weewx start
```
