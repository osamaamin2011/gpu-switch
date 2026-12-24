# How it works

The app has two parts. The window (`gpu-switch.py`) runs as you and only reads. The helper (`gpu-switch-helper`) runs as root through polkit, once per switch, and accepts only `switch linux`, `switch windows` and `restore`.

## What decides who gets the GPU

One generated file, `/etc/default/grub.d/99-gpu-switch.cfg`, sets the kernel options. Your own `/etc/default/grub` is not edited.

| Mode | Kernel options |
|---|---|
| Linux | IOMMU on, no device IDs |
| Windows | IOMMU on, `vfio-pci.ids=<your GPU>`, and the NVIDIA and nouveau drivers blocked |

Device IDs set in modprobe or initramfs files would override this, because they are copied into the boot image. The helper removes them once and rebuilds the image.

## Files it may change

- `/etc/default/grub.d/99-gpu-switch.cfg`
- `/etc/modprobe.d/gpu-switch.conf` and `/etc/modules-load.d/gpu-switch.conf` (Windows mode)
- vfio device IDs in `/etc/modprobe.d`, `/usr/lib/modprobe.d`, `/etc/modules-load.d`, `/etc/modules` and `/etc/initramfs-tools/modules`
- `blacklist-nvidia.conf`, `nvidia-kms.conf`, `/etc/prime-discrete` and `61-hide-nvidia.rules`
- `~/.winboat/docker-compose.yml`, only the GPU arguments and `/dev/vfio` devices

Originals are kept in `/var/lib/gpu-switch`. The log is `/var/log/gpu-switch.log`.

## One switch, step by step

1. Check the computer and refuse if the mode is not safe.
2. Shut down Windows in WinBoat if it is running.
3. Back up, then write the settings.
4. Rebuild the boot image if needed.
5. Recreate the WinBoat container with or without the GPU.
6. Update GRUB and read the result back.

If any step fails, all files go back to how they were. Shutdown, sleep and apt are held off while this runs.

At the next start in Windows mode, a small service hands any other function of the GPU, such as its audio or USB-C controller, to vfio-pci.
