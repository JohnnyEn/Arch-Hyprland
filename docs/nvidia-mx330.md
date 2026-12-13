# GeForce MX330 on an Intel hybrid laptop

Start with the existing graphics setup and confirm that Hyprland starts on the Intel iGPU. The desktop installer uses the graphics mode configured by the system. Handle the proprietary NVIDIA driver and EnvyControl as a separate task.

## Restore hybrid mode with the 580xx driver

1. Keep a working TTY login and a system snapshot or backup. Confirm that the NVIDIA adapter is an MX330 and note the running kernel.

   `@sh
   lspci -nnk -d 10de:
   uname -r
   `@

2. Update Arch or EndeavourOS with `sudo pacman -Syu`. Install the headers for each kernel you intend to boot. For example, the regular Arch `linux` kernel uses `linux-headers` and `linux-lts` uses `linux-lts-headers`.
3. Review and install `nvidia-580xx-dkms` and `nvidia-580xx-utils` from the AUR. Add `lib32-nvidia-580xx-utils` if you use NVIDIA with 32-bit applications and have multilib enabled. Arch's 590 series and open kernel modules target newer GPUs. Review the real package conflicts if the machine already has another NVIDIA driver series. [Arch Linux driver transition](https://archlinux.org/news/nvidia-590-driver-drops-pascal-support-main-packages-switch-to-open-kernel-modules/)
4. Check `dkms status` for the kernel you will boot. Use that machine's existing initramfs and bootloader workflow if its package hooks require follow-up. EndeavourOS installations can use different workflows for dracut and mkinitcpio. [EndeavourOS dracut documentation](https://discovery.endeavouros.com/installation/dracut/2022/12/) · [ArchWiki initramfs documentation](https://wiki.archlinux.org/title/Arch_boot_process#initramfs)
5. With EnvyControl installed, select hybrid mode from a TTY, then reboot when ready. After the reboot, check both GPUs with `lspci -nnk` and check that `nvidia-smi` can see the MX330. [EnvyControl usage](https://github.com/bayasdev/envycontrol#usage)

   `@sh
   envycontrol --query
   sudo envycontrol -s hybrid
   `@

## Return to the Intel iGPU

From a TTY on a machine managed by EnvyControl, select integrated mode and reboot when ready.

`@sh
sudo envycontrol -s integrated
`@

If the system cannot reach a TTY, boot from your known-good system snapshot or use the distribution's recovery environment.
