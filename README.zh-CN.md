[English](README.md) · [العربية](README.ar.md) · [简体中文](README.zh-CN.md) · [Español](README.es.md)

# 显卡切换（GPU Switch）

通过一个简单的窗口，将 NVIDIA 显卡分配给 Linux 或 Windows 虚拟机，无需使用终端。

<img src="docs/images/main-zh.png" width="480" alt="显卡切换主窗口">

- **Linux 模式：** 由 NVIDIA 驱动使用显卡，用于渲染、本地 AI、游戏和外接显示器。
- **Windows 模式：** 显卡对 Linux 隐藏，由 Windows 虚拟机（例如 [WinBoat](https://github.com/winboat-org/winboat)）直接使用。

切换在重启后生效。

## 安装之前

> [!WARNING]
> 本应用会修改启动设置。它会先备份、再验证，任何步骤失败都会撤销全部更改。但仍请备份重要文件，并准备一个可启动 U 盘。

需要：

- Ubuntu 24.04 或更高版本，或基于它的系统。Debian 13 应该可用，但未经测试。
- GRUB 启动菜单（上述系统默认使用）。
- 一块 NVIDIA 显卡，并已安装驱动。
- 集成显卡，且有屏幕在其上运行。笔记本电脑请在 BIOS 中选择混合显卡模式；台式机请将显示器接到主板接口。
- 在 BIOS 中启用 VT-d（Intel）或 IOMMU/SVM（AMD）。

不支持：切换 AMD 或 Intel 独立显卡、两块 NVIDIA 显卡、Fedora、Arch，以及使用 supergfxctl、system76-power 或 driverctl 的电脑。

## 安装

1. 从[最新版本页面](https://github.com/osamaamin2011/gpu-switch/releases/latest)下载 `.deb` 文件。
2. 双击文件并选择安装。
3. 从应用列表中打开“显卡切换”。

如果双击无效，请在文件所在文件夹中运行：

```sh
sudo apt install ./gpu-switch_2.1.0_all.deb
```

## 使用

1. 选择 **Linux** 或 **Windows**，然后点击切换按钮。
2. 输入密码。
3. 按提示重启。系统会通知切换是否成功。

首次切换到 Windows 时，可能需要一次性设置和额外的一次重启；首次切换也可能需要几分钟来准备启动文件。

在 Docker 上运行的 **WinBoat** 会自动配置：Windows 模式下添加显卡，Linux 模式下移除。如果 Windows 正在运行，会先将其关闭，其磁盘不受影响。

**开机时启动 Windows** 用于开启或关闭自动启动。它与 WinBoat 中的 “Auto Start Container” 是同一设置，切换显卡后保持不变。开启时，如果 Windows 在关机前已正常关闭，Docker 不会自动启动它。

**其他虚拟机：** 切换到 Windows 模式并重启后，请自行将显卡及其音频设备作为 PCI 设备添加到虚拟机。

如需更改语言，请打开菜单并选择“语言”。

## 遇到问题

| 现象 | 解决方法 |
|---|---|
| 重启后显示“显卡未就绪” | 再重启一次；若仍存在，请在菜单中选择“打开日志”。 |
| 没有屏幕连接到集成显卡 | 在 BIOS 中启用混合显卡，或将显示器接到主板。 |
| 显卡隔离（IOMMU）未开启 | 在 BIOS 中启用 VT-d 或 IOMMU/SVM。 |
| Windows 模式下外接显示器黑屏 | 若显示器接在 NVIDIA 显卡上，这是正常现象。 |
| 无法更新 WinBoat | 请确认 Docker 正在运行，且您的账户有权使用它。 |

**桌面无法启动：** 在 GRUB 菜单中打开高级选项，进入恢复模式的 root 终端并运行：

```sh
mount -o remount,rw /
rm /etc/default/grub.d/99-gpu-switch.cfg
update-grub
reboot
```

然后打开应用，选择“恢复原始设置”。

报告问题时，请在菜单中选择“复制诊断报告”，并粘贴到[新议题](https://github.com/osamaamin2011/gpu-switch/issues/new/choose)中。报告不含密码，但发布前请先查看内容。

## 撤销或卸载

菜单中的“恢复原始设置”会将所有文件恢复到首次切换之前的状态。卸载也有同样效果：

```sh
sudo apt remove gpu-switch
```

## 测试情况

已在 Ubuntu 24.04 和 26.04 上使用模拟硬件测试切换、撤销和卸载。其他电脑上的实际测试还很少，欢迎反馈结果。

## 许可证

[MIT](LICENSE) © 2026 Osama Amin
