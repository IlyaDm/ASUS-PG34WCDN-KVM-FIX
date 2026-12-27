# ASUS PG34WCDN Auto KVM fix

Unofficial experimental firmware for the **ROG Swift OLED PG34WCDN**, based on **MCM102**.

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

## Which file do I need?

For a USB flash drive update, download only **[PG34WCDN.bin](https://github.com/IlyaDm/ASUS-PG34WCDN-KVM-FIX/raw/refs/heads/main/PG34WCDN.bin)**. Keep this exact filename. The official and modified images share the same name, so store them in separate folders.

| File | Purpose |
| --- | --- |
| [PG34WCDN.bin](PG34WCDN.bin) | Modified MCM102 firmware for the monitor's USB updater. |
| [patch_firmware.py](patch_firmware.py) | Optional Python 3 script that creates the same BIN locally from an original ASUS MCM102 image. It never writes to the monitor. |
| [firmware_changes.txt](firmware_changes.txt) | SHA-256 hashes for both images and a list of all 11 changed bytes, with offsets and before/after values. |

## How to update the monitor from a USB flash drive

These steps follow the USB procedure in `USBFlashDriveUpdate/USB Update SOP 20250425.pdf` from the [ASUS MCM102 package](https://rog.asus.com/monitors/32-to-34-inches/rog-swift-oled-pg34wcdn/helpdesk_bios/). The firmware linked here is an unofficial modification. No Windows updater or Python installation is needed.

1. **Check the model.** Confirm that the monitor is a **PG34WCDN**. Record your current OSD settings and make sure power will remain stable throughout the update.
2. **Prepare a FAT32 USB flash drive.** If the drive is already FAT32, skip formatting. Back up any files before formatting because it erases the drive.
3. **Copy [PG34WCDN.bin](https://github.com/IlyaDm/ASUS-PG34WCDN-KVM-FIX/raw/refs/heads/main/PG34WCDN.bin) to the root of the drive.** For example, use `E:\PG34WCDN.bin` if Windows assigns the drive letter E. Check for duplicate extensions or suffixes such as `(1)`.
4. **Verify the file on the drive.** In PowerShell, run `Get-FileHash E:\PG34WCDN.bin -Algorithm SHA256` with your drive letter. Compare the result with **Patched SHA256** in [firmware_changes.txt](firmware_changes.txt). Stop if it differs.
5. **Connect the drive to the monitor.** Safely eject it from the computer. With the monitor on, plug it directly into the rear USB-A port closest to the power connector, shown on page 2 of the ASUS USB guide.

   ![ASUS USB update guide, page 2. The red outline marks the USB-A port beside the power connector.](docs/images/asus-usb-port.png)

6. **Start the update.** Press the center Menu joystick straight in and hold it for **5 seconds**. Release it when the USB update progress window appears.

   ![ASUS USB update guide, page 3. Press and hold the center Menu joystick marked 2 for five seconds.](docs/images/asus-menu-button.png)

7. **Wait for the automatic restart.** ASUS estimates about **2 minutes**. **Do not disconnect power, turn off the monitor or remove the drive during the update.** Wait for the success message and automatic restart before removing the drive.
8. **Check Auto KVM.** Confirm the [settings above](#problem-and-setup). Let one computer turn off its display while it stays running. Select that input and use the shared keyboard or mouse to wake the display. Repeat in the other direction.

If the update never starts and the monitor remains in normal operation, recheck FAT32, the filename, the root directory and the USB port. If progress appears to stall, keep power connected. The estimated duration is not a timeout.

## Reproduce the firmware (optional)

Extract the original USBFlashDriveUpdate/PG34WCDN.bin from the [ASUS MCM102 package](https://rog.asus.com/monitors/32-to-34-inches/rog-swift-oled-pg34wcdn/helpdesk_bios/). From the repository directory, run the following commands with the path to your original image.

~~~sh
mkdir output
cd output
python ../patch_firmware.py /path/to/USBFlashDriveUpdate/PG34WCDN.bin
~~~

The script checks the original SHA-256 and writes PG34WCDN.bin in the output directory. It refuses to overwrite existing files. Compare the printed hashes and offsets with firmware_changes.txt.

## How it works

Static analysis suggests that the normal automatic KVM check depends on video status. The patch adds a call to the existing KVM check at the common input-change exit and reuses an equivalent register restore and return sequence. The original video-status check remains in place. The only changes are ten bytes starting at file offset 0x118658 and the CRC-8 at 0x31FFFF. No updater modifications are required by the builder.

## Results on one unit

- Switching worked in both directions between DisplayPort + USB-B and USB-C. The first wake took roughly 30 seconds. Subsequent switches were prompt.
- 3440 × 1440 at 360 Hz worked with DSC enabled. USB-C charging and OLED pixel cleaning were observed.
- The NVIDIA driver recognized G-SYNC Compatible. VRR flicker was reported before the patch. In-game VRR, HDR, all standby transitions and long-term reliability have not been fully validated.

When testing, use a harmless text editor on both hosts to check which computer receives input before typing anything sensitive.
