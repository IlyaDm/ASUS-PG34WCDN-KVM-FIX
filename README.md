# ASUS PG34WCDN Auto KVM fix

Unofficial experimental firmware for the **ROG Swift OLED PG34WCDN**, based on **MCM102**. Build B lets the monitor switch the keyboard and mouse to the selected computer even when that computer has stopped sending video.

> **Risk of permanent device failure.** Tested on one monitor. Automatic rollback and recovery after a failed flash have not been verified. This project is independent of ASUS. Do not use this image on another model. A matching checksum confirms file identity only.

## Problem and setup

With stock MCM102, selecting a source showing "No Signal" left USB peripherals connected to the previous computer. Waking the selected display from the laptop's built-in keyboard caused USB to switch. Manual KVM selection also worked without video.

The test used two running computers with display output turned off by inactivity. Waking a computer from system sleep or hibernation was not tested.

| Monitor setting | Tested value |
| --- | --- |
| Auto KVM Detection | On |
| DisplayPort KVM mapping | USB-B |
| USB-C KVM mapping | USB-C |
| USB Hub On During Standby | On |
| Auto Input Detection | Off |

## Files and reproducibility

- [Build B firmware](PG34WCDN_MCM102_KVM_B_LAB_ONLY.bin) — 3,276,800 bytes.
- [Offline Python builder](build_lab.py) — standard library only. Does not flash the monitor.
- [SHA-256 hashes and complete byte diff](diff.txt)

To reproduce the image, extract the original MCM102 BIN from your own [ASUS firmware package](https://rog.asus.com/monitors/32-to-34-inches/rog-swift-oled-pg34wcdn/helpdesk_bios/). Run from an empty output directory because the builder refuses to overwrite an existing file.

~~~sh
python /path/to/build_lab.py /path/to/original.bin
~~~

Compare the printed hashes and offsets with diff.txt. The builder rejects any other input hash. The original file is left intact.

## How it works

Static analysis suggests that the normal automatic KVM check depends on video status. Build B adds a call to the existing KVM check at the common input-change exit and reuses an equivalent register restore and return sequence. The original video-status check remains in place. The only changes are ten bytes starting at file offset 0x118658 and the CRC-8 at 0x31FFFF. No updater modifications are required by the builder.

## Results on one unit

- Switching worked in both directions between DisplayPort + USB-B and USB-C. The first wake took roughly 30 seconds. Subsequent switches were prompt.
- 3440 × 1440 at 360 Hz worked with DSC enabled. USB-C charging and OLED pixel cleaning were observed.
- The NVIDIA driver recognized G-SYNC Compatible. VRR flicker was reported before the patch. In-game VRR, HDR, all standby transitions and long-term reliability have not been fully validated.

When testing, use a harmless text editor on both hosts to check which computer receives input before typing anything sensitive.
