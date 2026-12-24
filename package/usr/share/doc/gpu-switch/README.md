# GPU Switch

Gives a computer's NVIDIA GPU either to Linux or to a Windows virtual machine
(WinBoat, or any QEMU/libvirt VM). The change applies at the next restart.

Needs: Ubuntu 24.04+ or Debian 13+ (or a system based on them), GRUB, one NVIDIA
GPU, integrated graphics that drive a screen, and VT-d / AMD IOMMU on in the BIOS.

Not supported: AMD or Intel discrete GPUs, two NVIDIA GPUs, systems without GRUB,
and use alongside supergfxctl, system76-power or driverctl.

Every file it changes is backed up first. "Restore Original Settings" in the menu,
or removing the package, puts the original files back.

WinBoat is set up automatically when it runs on Docker. For other virtual machines,
add the GPU to the machine yourself while the app is in Windows mode.
