[English](README.md) · [العربية](README.ar.md) · [简体中文](README.zh-CN.md) · [Español](README.es.md)

<img src="package/usr/share/icons/hicolor/scalable/apps/io.github.osamaamin2011.GpuSwitch.svg" width="96" alt="">

# GPU Switch

Hand your NVIDIA GPU to Linux, or to a Windows virtual machine, from a simple window. No terminal needed.

<img src="docs/images/main-en.png" width="480" alt="GPU Switch window with a Linux card and a Windows card">

- **Linux mode:** the NVIDIA driver uses the GPU for rendering, local AI, games and external displays.
- **Windows mode:** the GPU is hidden from Linux, so a Windows virtual machine such as [WinBoat](https://github.com/winboat-org/winboat) can use it directly.

The change takes effect after a restart. That is slower than switching live, but it avoids the freezes that come from pulling a GPU away from running programs.

## Before you install

> [!WARNING]
> This app edits boot settings. It backs them up, checks the result and undoes everything if a step fails, but keep a backup of your important files and a bootable USB stick at hand.

You need:

- Ubuntu 24.04 or newer, or a system based on it. Debian 13 should work but has not been tested.
- The GRUB boot menu, which these systems use by default.
- One NVIDIA GPU, with its driver installed.
- Integrated graphics with a screen running on them. On a laptop, choose hybrid graphics in the BIOS. On a desktop, connect a monitor to the motherboard.
- VT-d (Intel) or IOMMU/SVM (AMD) turned on in the BIOS.

Not supported: AMD or Intel graphics cards as the switched GPU, two NVIDIA GPUs, Fedora, Arch, and computers that use supergfxctl, system76-power or driverctl.

## Install

1. Download the `.deb` file from the [latest release](https://github.com/osamaamin2011/gpu-switch/releases/latest).
2. Double-click it and choose **Install**.
3. Open **GPU Switch** from your apps.

If double-clicking does nothing, run this in the folder with the file:

```sh
sudo apt install ./gpu-switch_2.1.0_all.deb
```

## Use

1. Choose **Linux** or **Windows**, then press the switch button.
2. Enter your password.
3. Restart when asked. A notification tells you whether the switch worked.

The first switch to Windows may ask for a one-time setup and an extra restart. The first switch can also take a few minutes while boot files are prepared.

**WinBoat** on Docker is set up for you: the GPU is added in Windows mode and removed in Linux mode, so Windows still opens without it. If Windows is running, it is shut down first. Its disk is never touched.

**Start Windows with the computer** turns automatic start on or off. It is the same setting as "Auto Start Container" in WinBoat, and it is kept when you switch the GPU. When on, Docker does not start Windows if it was shut down normally before the computer was turned off.

**Other virtual machines** (virt-manager, QEMU): switch to Windows mode, restart, then add the GPU and its audio device to the machine as PCI devices.

To change the language, open the menu and choose **Language**.

## If something goes wrong

| What you see | What to do |
|---|---|
| "GPU is not ready" after a restart | Restart once more. If it stays, choose **Open Log** in the menu. |
| "No screen is running on the integrated graphics" | Turn on hybrid graphics in the BIOS, or plug the monitor into the motherboard. |
| "GPU isolation (IOMMU) is off" | Turn on VT-d or IOMMU/SVM in the BIOS. |
| The external display is black in Windows mode | Expected if it is connected to the NVIDIA GPU. Switch back to Linux to use it. |
| WinBoat could not be updated | Check that Docker is running and that your account may use it. |

**The desktop does not start:** in the GRUB menu, open *Advanced options*, start a recovery entry, choose the root shell and run:

```sh
mount -o remount,rw /
rm /etc/default/grub.d/99-gpu-switch.cfg
update-grub
reboot
```

This returns the boot menu to your own settings. Then open the app and choose **Restore Original Settings**.

To report a problem, choose **Copy Report for Support** in the menu and paste it into a [new issue](https://github.com/osamaamin2011/gpu-switch/issues/new/choose). The report lists your hardware, boot options and the end of the log. It has no passwords, but read it before you post it.

## Undo or uninstall

**Restore Original Settings** in the menu puts every file back as it was before the first switch. Uninstalling does the same:

```sh
sudo apt remove gpu-switch
```

## How well tested it is

Switching, undo and uninstall were tested on Ubuntu 24.04 and 26.04 with simulated hardware. It was developed for an Acer Predator with an RTX 5070 Ti. Other computers have had little real-world testing, so reports are welcome, whether it worked or not.

[How it works](docs/HOW-IT-WORKS.md) · [Changelog](CHANGELOG.md)

## Build

```sh
./build.sh
```

The package is written to `dist/`.

## License

[MIT](LICENSE) © 2026 Osama Amin. NVIDIA, Windows and WinBoat belong to their owners, and this project is not affiliated with them.
