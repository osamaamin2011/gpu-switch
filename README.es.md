[English](README.md) · [العربية](README.ar.md) · [简体中文](README.zh-CN.md) · [Español](README.es.md)

# Cambio de GPU (GPU Switch)

Asigna tu GPU NVIDIA a Linux o a una máquina virtual con Windows desde una ventana sencilla, sin usar la terminal.

<img src="docs/images/main-es.png" width="480" alt="Ventana principal de Cambio de GPU">

- **Modo Linux:** el controlador NVIDIA usa la GPU para renderizado, IA local, juegos y pantallas externas.
- **Modo Windows:** la GPU queda oculta para Linux y la usa directamente una máquina virtual con Windows, como [WinBoat](https://github.com/winboat-org/winboat).

El cambio se aplica al reiniciar.

## Antes de instalar

> [!WARNING]
> Esta aplicación modifica los ajustes de arranque. Guarda una copia, comprueba el resultado y lo deshace todo si falla algún paso. Aun así, ten una copia de tus archivos importantes y una memoria USB de arranque.

Necesitas:

- Ubuntu 24.04 o posterior, o un sistema basado en él. Debian 13 debería funcionar, pero no se ha probado.
- El menú de arranque GRUB, que estos sistemas usan de forma predeterminada.
- Una GPU NVIDIA con su controlador instalado.
- Gráficos integrados con una pantalla en uso. En un portátil, elige gráficos híbridos en la BIOS. En un equipo de sobremesa, conecta un monitor a la placa base.
- VT-d (Intel) o IOMMU/SVM (AMD) activado en la BIOS.

No es compatible con: GPU dedicadas AMD o Intel, dos GPU NVIDIA, Fedora, Arch, ni equipos que usen supergfxctl, system76-power o driverctl.

## Instalar

1. Descarga el archivo `.deb` de la [última versión](https://github.com/osamaamin2011/gpu-switch/releases/latest).
2. Haz doble clic en él y elige instalar.
3. Abre **Cambio de GPU** desde tus aplicaciones.

Si el doble clic no funciona, ejecuta esto en la carpeta del archivo:

```sh
sudo apt install ./gpu-switch_2.1.0_all.deb
```

## Usar

1. Elige **Linux** o **Windows** y pulsa el botón de cambio.
2. Escribe tu contraseña.
3. Reinicia cuando se te pida. Una notificación te dirá si el cambio funcionó.

El primer cambio a Windows puede necesitar una preparación única y un reinicio adicional. El primer cambio también puede tardar unos minutos.

**WinBoat** en Docker se configura solo: la GPU se añade en el modo Windows y se quita en el modo Linux. Si Windows está en marcha, primero se apaga. Su disco no se toca.

**Iniciar Windows con el equipo** activa o desactiva el inicio automático. Es el mismo ajuste que "Auto Start Container" en WinBoat y se conserva al cambiar la GPU. Si está activado, Docker no inicia Windows cuando este se apagó con normalidad antes de apagar el equipo.

**Otras máquinas virtuales:** cambia al modo Windows, reinicia y añade tú la GPU y su dispositivo de audio como dispositivos PCI.

Para cambiar el idioma, abre el menú y elige **Idioma**.

## Si algo falla

| Lo que ves | Qué hacer |
|---|---|
| «La GPU no está lista» tras reiniciar | Reinicia otra vez. Si sigue igual, elige **Abrir registro** en el menú. |
| Ninguna pantalla usa los gráficos integrados | Activa los gráficos híbridos en la BIOS o conecta el monitor a la placa base. |
| El aislamiento (IOMMU) está desactivado | Activa VT-d o IOMMU/SVM en la BIOS. |
| La pantalla externa está en negro en el modo Windows | Es normal si está conectada a la GPU NVIDIA. |
| No se pudo actualizar WinBoat | Comprueba que Docker esté en marcha y que tu cuenta pueda usarlo. |

**El escritorio no arranca:** en el menú GRUB, abre las opciones avanzadas, entra en el modo de recuperación, elige la consola de root y ejecuta:

```sh
mount -o remount,rw /
rm /etc/default/grub.d/99-gpu-switch.cfg
update-grub
reboot
```

Después abre la aplicación y elige **Restaurar ajustes originales**.

Para informar de un problema, elige **Copiar informe de soporte** en el menú y pégalo en una [incidencia nueva](https://github.com/osamaamin2011/gpu-switch/issues/new/choose). El informe no contiene contraseñas, pero léelo antes de publicarlo.

## Deshacer o desinstalar

**Restaurar ajustes originales** devuelve todos los archivos a como estaban antes del primer cambio. Desinstalar hace lo mismo:

```sh
sudo apt remove gpu-switch
```

## Qué se ha probado

El cambio, la restauración y la desinstalación se probaron en Ubuntu 24.04 y 26.04 con hardware simulado. Hay pocas pruebas reales en otros equipos, así que se agradece cualquier informe.

## Licencia

[MIT](LICENSE) © 2026 Osama Amin
