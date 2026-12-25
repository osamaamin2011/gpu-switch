"""Every sentence the app shows. Order: English, Arabic, Simplified Chinese, Spanish."""
import json
import os

LANGS = ("en", "ar", "zh", "es")
LANG_NAMES = {"en": "English", "ar": "العربية", "zh": "简体中文", "es": "Español"}
SETTINGS = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "gpu-switch.json")

T = {
    "app": ("GPU Switch", "مبدّل بطاقة الرسوميات", "显卡切换", "Cambio de GPU"),
    "linux": ("Linux", "لينكس", "Linux", "Linux"),
    "windows": ("Windows", "ويندوز", "Windows", "Windows"),
    # menu
    "menu": ("Menu", "القائمة", "菜单", "Menú"),
    "m_refresh": ("Refresh Status", "تحديث الحالة", "刷新状态", "Actualizar estado"),
    "m_log": ("Open Log", "فتح السجل", "打开日志", "Abrir registro"),
    "m_report": ("Copy Report for Support", "نسخ تقرير للدعم الفني", "复制诊断报告", "Copiar informe de soporte"),
    "m_restore": ("Restore Original Settings…", "استعادة الإعدادات الأصلية…", "恢复原始设置…", "Restaurar ajustes originales…"),
    "m_language": ("Language", "اللغة", "语言", "Idioma"),
    "m_auto": ("Same as System", "لغة النظام", "跟随系统", "La del sistema"),
    "m_about": ("About GPU Switch", "حول البرنامج", "关于", "Acerca de"),
    # status
    "checking": ("Checking…", "جارٍ الفحص…", "正在检查…", "Comprobando…"),
    "with": ("GPU belongs to {mode}", "البطاقة مخصّصة لنظام {mode}", "显卡当前归 {mode} 使用", "La GPU es de {mode}"),
    "ready_windows": ("Isolated from Linux and ready for the virtual machine.", "البطاقة معزولة عن لينكس وجاهزة للجهاز الافتراضي.",
                      "已与 Linux 隔离，可供虚拟机使用。", "Aislada de Linux y lista para la máquina virtual."),
    "ready_linux": ("The driver is running and the GPU is ready to use.", "برنامج التعريف يعمل والبطاقة جاهزة للاستخدام.",
                    "驱动程序运行正常，显卡可以使用。", "El controlador funciona y la GPU está lista."),
    "no_card": ("No NVIDIA GPU found", "لم يُعثر على بطاقة إنفيديا", "未找到 NVIDIA 显卡", "No se encontró una GPU NVIDIA"),
    "no_card_sub": ("Restart the computer, and check that the GPU is enabled in the BIOS.",
                    "أعد تشغيل الجهاز، وتأكد من تفعيل البطاقة في إعدادات البيوس.",
                    "请重启电脑，并确认 BIOS 中已启用独立显卡。",
                    "Reinicia el equipo y comprueba que la GPU esté activada en la BIOS."),
    "not_ready": ("GPU is not ready", "البطاقة غير جاهزة", "显卡未就绪", "La GPU no está lista"),
    "not_ready_sub": ("{mode} mode is selected, but the GPU did not start in it. Restart, and open the log if it happens again.",
                      "الوضع المختار هو {mode}، لكن البطاقة لم تعمل به. أعد التشغيل، وإذا تكررت المشكلة فافتح السجل.",
                      "已选择 {mode} 模式，但显卡未能按该模式启动。请重启；若问题仍在，请打开日志。",
                      "Está elegido el modo {mode}, pero la GPU no arrancó en él. Reinicia y, si se repite, abre el registro."),
    "after_restart": ("It will belong to {mode} after a restart.", "ستُخصَّص لنظام {mode} بعد إعادة التشغيل.",
                      "重启后将归 {mode} 使用。", "Será de {mode} después de reiniciar."),
    "banner": ("Restart to finish switching to {mode}", "أعد التشغيل لإتمام التبديل إلى {mode}",
               "重启以完成切换到 {mode}", "Reinicia para terminar el cambio a {mode}"),
    "restart": ("Restart", "إعادة التشغيل", "重启", "Reiniciar"),
    "tag_now": ("Active", "الوضع الحالي", "使用中", "Activo"),
    "tag_next": ("After restart", "بعد إعادة التشغيل", "重启后", "Tras reiniciar"),
    "card_linux": ("Rendering, local AI, games and external displays on Linux.",
                   "للتصيير والذكاء الاصطناعي المحلي والألعاب والشاشات الخارجية على لينكس.",
                   "在 Linux 上用于渲染、本地 AI、游戏和外接显示器。",
                   "Renderizado, IA local, juegos y pantallas externas en Linux."),
    "card_windows": ("Hidden from Linux, so a Windows virtual machine can use it directly.",
                     "مخفية عن لينكس، ويستخدمها جهاز ويندوز الافتراضي مباشرةً.",
                     "对 Linux 隐藏，由 Windows 虚拟机直接使用。",
                     "Oculta para Linux; la usa directamente una máquina virtual con Windows."),
    # button
    "b_switch": ("Switch GPU to {mode}", "تبديل البطاقة إلى {mode}", "将显卡切换到 {mode}", "Cambiar la GPU a {mode}"),
    "b_repair": ("Repair {mode} mode", "إصلاح وضع {mode}", "修复 {mode} 模式", "Reparar el modo {mode}"),
    "b_same": ("Choose the other mode to switch", "اختر الوضع الآخر للتبديل", "请选择另一种模式", "Elige el otro modo para cambiar"),
    # details
    "details": ("Details", "التفاصيل", "详细信息", "Detalles"),
    "d_gpu": ("GPU", "البطاقة", "显卡", "GPU"),
    "d_driver": ("Driver in use", "برنامج التعريف المستخدم", "当前驱动", "Controlador en uso"),
    "d_display": ("External display on this GPU", "شاشة خارجية موصولة بهذه البطاقة", "连接到此显卡的外接显示器", "Pantalla externa en esta GPU"),
    "missing": ("Not found", "غير موجودة", "未找到", "No encontrada"),
    "none": ("None", "لا يوجد", "无", "Ninguno"),
    "reserved": ("Reserved for Windows", "محجوزة لنظام ويندوز", "已为 Windows 保留", "Reservada para Windows"),
    "wb_none": ("Not installed", "غير مثبّت", "未安装", "No instalado"),
    "wb_docker": ("Docker is not running", "خدمة دوكر متوقفة", "Docker 未运行", "Docker no está en marcha"),
    "wb_runtime": ("Uses Podman; its settings are not changed", "يستخدم بودمان، ولن تتغير إعداداته",
                   "使用 Podman，不会更改其设置", "Usa Podman; sus ajustes no se modifican"),
    "wb_unknown": ("Settings could not be read", "تعذّرت قراءة إعداداته", "无法读取其设置", "No se pudieron leer sus ajustes"),
    "wb_running": ("Running", "قيد التشغيل", "正在运行", "En marcha"),
    "wb_stopped": ("Stopped", "متوقف", "已停止", "Detenido"),
    "wb_gpu": ("set up with the GPU", "مُعدّ لاستخدام البطاقة", "已配置显卡", "configurado con la GPU"),
    "wb_nogpu": ("set up without the GPU", "مُعدّ من دون البطاقة", "未配置显卡", "configurado sin la GPU"),
    "sep": (", ", "، ", "，", ", "),
    "disp_on": ("Connected", "موصولة", "已连接", "Conectada"),
    "disp_free": ("Available, none connected", "متاحة، ولا توجد شاشة موصولة", "可用，未连接", "Disponible, ninguna conectada"),
    "disp_off": ("Not available to Linux in this mode", "غير متاحة لنظام لينكس في هذا الوضع", "此模式下 Linux 无法使用", "No disponible para Linux en este modo"),
    # start with the computer
    "auto": ("Start Windows with the computer", "تشغيل ويندوز مع بدء تشغيل الجهاز", "开机时启动 Windows", "Iniciar Windows con el equipo"),
    "auto_sub": ("When off, Windows starts only when you open it. Switching the GPU does not change this.",
                 "عند إيقافه، لا يبدأ ويندوز إلا عندما تفتحه بنفسك. ولا يتغيّر هذا الاختيار عند تبديل البطاقة.",
                 "关闭后，仅在您打开时才启动 Windows。切换显卡不会更改此选项。",
                 "Si está desactivado, Windows solo se inicia cuando lo abres. Cambiar la GPU no altera esta opción."),
    "auto_on": ("Windows will start with the computer", "سيبدأ ويندوز مع تشغيل الجهاز", "Windows 将随电脑启动", "Windows se iniciará con el equipo"),
    "auto_off": ("Windows will start only when you open it", "لن يبدأ ويندوز إلا عندما تفتحه بنفسك", "仅在您打开时启动 Windows", "Windows solo se iniciará cuando lo abras"),
    "auto_failed": ("The setting could not be saved. Check that Docker is running.", "تعذّر حفظ الإعداد. تأكّد من أن خدمة دوكر تعمل.",
                    "无法保存设置。请确认 Docker 正在运行。", "No se pudo guardar el ajuste. Comprueba que Docker esté en marcha."),
    # confirm
    "ask": ("Switch the GPU to {mode}?", "هل تريد تبديل البطاقة إلى {mode}؟", "将显卡切换到 {mode}？", "¿Cambiar la GPU a {mode}?"),
    "ask_body": ("You will be asked for your password once. The switch finishes after a restart.",
                 "ستُطلب منك كلمة المرور مرة واحدة، ويكتمل التبديل بعد إعادة التشغيل.",
                 "需要输入一次密码。重启后切换完成。",
                 "Se te pedirá la contraseña una vez. El cambio termina después de reiniciar."),
    "ask_winboat": ("WinBoat's settings will be updated to match. Its Windows disk is not touched.",
                    "ستُحدَّث إعدادات وين بوت لتوافق الوضع الجديد، ولن يُمسّ قرص ويندوز.",
                    "WinBoat 的设置会随之更新，其 Windows 磁盘不受影响。",
                    "Los ajustes de WinBoat se actualizarán. Su disco de Windows no se toca."),
    "ask_running": ("Windows is running in WinBoat and will be shut down. Save your work in it first.",
                    "نظام ويندوز يعمل الآن في وين بوت وسيُغلق. احفظ عملك فيه أولًا.",
                    "WinBoat 中的 Windows 正在运行，将被关闭。请先保存其中的工作。",
                    "Windows está en marcha en WinBoat y se apagará. Guarda antes tu trabajo."),
    "ask_display": ("The external display will turn off after the restart, because it is connected to this GPU.",
                    "ستتوقف الشاشة الخارجية بعد إعادة التشغيل لأنها موصولة بهذه البطاقة.",
                    "外接显示器连接在此显卡上，重启后将无法使用。",
                    "La pantalla externa se apagará tras reiniciar, porque está conectada a esta GPU."),
    "cancel": ("Cancel", "إلغاء", "取消", "Cancelar"),
    "go": ("Switch", "تبديل", "切换", "Cambiar"),
    "go_running": ("Shut Down Windows and Switch", "إغلاق ويندوز والتبديل", "关闭 Windows 并切换", "Apagar Windows y cambiar"),
    "prepare": ("One-time setup needed", "يلزم إعداد لمرة واحدة", "需要一次性设置", "Hace falta una preparación única"),
    "prepare_body": ("GPU isolation is not switched on yet on this computer. Set it up and restart, then open this app again and switch to Windows.",
                     "خاصية عزل البطاقة غير مفعّلة بعد على هذا الجهاز. فعّلها وأعد التشغيل، ثم افتح البرنامج مجددًا وبدّل إلى ويندوز.",
                     "此电脑尚未启用显卡隔离。请先完成设置并重启，然后再次打开本应用切换到 Windows。",
                     "El aislamiento de la GPU aún no está activado en este equipo. Prepáralo y reinicia; después abre esta aplicación y cambia a Windows."),
    "prepare_go": ("Set Up", "بدء الإعداد", "开始设置", "Preparar"),
    # progress
    "p_switch": ("Switching to {mode}", "جارٍ التبديل إلى {mode}", "正在切换到 {mode}", "Cambiando a {mode}"),
    "p_restore": ("Restoring", "جارٍ الاستعادة", "正在恢复", "Restaurando"),
    "p_password": ("Waiting for your password…", "في انتظار كلمة المرور…", "等待输入密码…", "Esperando tu contraseña…"),
    "p_wait": ("Do not turn off the computer until this finishes.", "لا تُطفئ الجهاز حتى تنتهي جميع الخطوات.",
               "完成之前请勿关闭电脑。", "No apagues el equipo hasta que termine."),
    "s_check": ("Check this computer", "فحص الجهاز", "检查此电脑", "Comprobar el equipo"),
    "s_stop": ("Shut down Windows", "إغلاق ويندوز", "关闭 Windows", "Apagar Windows"),
    "s_backup": ("Back up current settings", "نسخ الإعدادات الحالية احتياطيًا", "备份当前设置", "Guardar copia de los ajustes"),
    "s_config": ("Write settings for the new mode", "كتابة إعدادات الوضع الجديد", "写入新模式的设置", "Escribir los ajustes del nuevo modo"),
    "s_initramfs": ("Prepare boot files (may take a few minutes)", "تجهيز ملفات الإقلاع (قد يستغرق بضع دقائق)",
                    "准备启动文件（可能需要几分钟）", "Preparar archivos de arranque (puede tardar unos minutos)"),
    "s_winboat": ("Update WinBoat", "تحديث إعدادات وين بوت", "更新 WinBoat", "Actualizar WinBoat"),
    "s_grub": ("Update and verify the boot menu", "تحديث قائمة الإقلاع والتحقق منها", "更新并验证启动菜单", "Actualizar y verificar el menú de arranque"),
    "s_rollback": ("Put everything back", "التراجع عن جميع التغييرات", "恢复所有更改", "Deshacer todos los cambios"),
    # results
    "done": ("Ready to restart", "الجهاز مستعد لإعادة التشغيل", "可以重启了", "Listo para reiniciar"),
    "done_body": ("The GPU will belong to {mode} after a restart.", "ستُخصَّص البطاقة لنظام {mode} بعد إعادة التشغيل.",
                  "重启后显卡将归 {mode} 使用。", "La GPU será de {mode} después de reiniciar."),
    "prepared_body": ("After the restart, open this app and switch to Windows.", "بعد إعادة التشغيل، افتح البرنامج وبدّل إلى ويندوز.",
                      "重启后，请打开本应用并切换到 Windows。", "Tras reiniciar, abre esta aplicación y cambia a Windows."),
    "already": ("Done. This computer is set to {mode} mode.", "تم. الجهاز مضبوط على وضع {mode}.", "完成。此电脑已设为 {mode} 模式。",
                "Listo. El equipo está en modo {mode}."),
    "later": ("Later", "لاحقًا", "稍后", "Más tarde"),
    "now": ("Restart Now", "إعادة التشغيل الآن", "立即重启", "Reiniciar ahora"),
    "restore": ("Restore original settings?", "هل تريد استعادة الإعدادات الأصلية؟", "恢复原始设置？", "¿Restaurar los ajustes originales?"),
    "restore_body": ("Every file goes back to how it was before the first switch. If Windows is running in WinBoat, it will be shut down. This takes a few minutes and needs a restart.",
                     "ستعود جميع الملفات إلى ما كانت عليه قبل أول تبديل. إذا كان ويندوز يعمل في وين بوت فسيُغلق. تستغرق العملية بضع دقائق وتتطلب إعادة التشغيل.",
                     "所有文件将恢复到首次切换之前的状态。如果 WinBoat 中的 Windows 正在运行，将被关闭。此过程需要几分钟，并需要重启。",
                     "Todos los archivos volverán a como estaban antes del primer cambio. Si Windows está en marcha en WinBoat, se apagará. Tarda unos minutos y hay que reiniciar."),
    "restore_go": ("Restore", "استعادة", "恢复", "Restaurar"),
    "restored": ("Original settings restored", "تمت استعادة الإعدادات الأصلية", "已恢复原始设置", "Ajustes originales restaurados"),
    "restored_body": ("Restart to apply them.", "أعد التشغيل لتطبيقها.", "重启后生效。", "Reinicia para aplicarlos."),
    "cancelled": ("Cancelled. Nothing was changed.", "أُلغيت العملية، ولم يتغير شيء.", "已取消，未作任何更改。", "Cancelado. No se cambió nada."),
    "log_empty": ("The log is empty. Nothing has been switched yet.", "السجل فارغ، ولم يُجرَ أي تبديل بعد.", "日志为空，尚未进行过切换。",
                  "El registro está vacío. Aún no se ha hecho ningún cambio."),
    "copied": ("Report copied", "نُسخ التقرير", "报告已复制", "Informe copiado"),
    "failed": ("The switch was not made", "لم يكتمل التبديل", "未能切换", "No se hizo el cambio"),
    "undone": ("No changes were left on this computer.", "لم يبقَ أي تغيير على هذا الجهاز.", "此电脑上没有留下任何更改。", "No quedó ningún cambio en el equipo."),
    "technical": ("Technical details", "تفاصيل تقنية", "技术详情", "Detalles técnicos"),
    "ok": ("OK", "حسنًا", "确定", "Aceptar"),
    "n_ok": ("The switch is complete.", "اكتمل التبديل بنجاح.", "切换已完成。", "El cambio se ha completado."),
    "n_bad": ("The GPU switch needs attention", "تبديل البطاقة يحتاج إلى مراجعة", "显卡切换需要检查", "El cambio de GPU necesita atención"),
    "n_bad_body": ("Open GPU Switch to see the status.", "افتح «مبدّل بطاقة الرسوميات» للاطلاع على الحالة.", "请打开“显卡切换”查看状态。", "Abre Cambio de GPU para ver el estado."),
    "about": ("Hands your NVIDIA GPU to Linux or to a Windows virtual machine, in one click.",
              "يخصّص بطاقة إنفيديا لنظام لينكس أو لجهاز ويندوز الافتراضي بضغطة واحدة.",
              "将 NVIDIA 显卡分配给 Linux 或 Windows 虚拟机。",
              "Asigna la GPU NVIDIA a Linux o a una máquina virtual con Windows."),
    "ab_version": ("Version {v}", "الإصدار {v}", "版本 {v}", "Versión {v}"),
    "ab_by": ("Developed by", "تطوير", "开发者", "Desarrollado por"),
    "ab_page": ("Project page", "صفحة المشروع", "项目主页", "Página del proyecto"),
    "ab_issue": ("Report a problem", "الإبلاغ عن مشكلة", "报告问题", "Informar de un problema"),
    "ab_license": ("License", "الترخيص", "许可证", "Licencia"),
    "ab_free": ("MIT: free to use, change and share", "رخصة \u2068MIT\u2069: متاح للاستخدام والتعديل والمشاركة مجانًا", "MIT：可自由使用、修改和分享",
                "MIT: libre para usar, modificar y compartir"),
    # errors
    "e_no_gpu": ("No NVIDIA GPU was found on this computer.", "لم يُعثر على بطاقة إنفيديا في هذا الجهاز.", "此电脑上未找到 NVIDIA 显卡。", "No se encontró ninguna GPU NVIDIA en este equipo."),
    "e_multi_gpu": ("This computer has more than one NVIDIA GPU, which is not supported.", "يحتوي هذا الجهاز على أكثر من بطاقة إنفيديا، وهذا غير مدعوم.",
                    "此电脑有多块 NVIDIA 显卡，暂不支持。", "Este equipo tiene más de una GPU NVIDIA, y eso no es compatible."),
    "e_no_grub": ("This system does not use the GRUB boot menu and tools this app needs.", "لا يستخدم هذا النظام قائمة الإقلاع والأدوات التي يحتاج إليها البرنامج.",
                  "此系统未使用本应用所需的 GRUB 启动菜单和工具。", "Este sistema no usa el menú de arranque GRUB ni las herramientas necesarias."),
    "e_conflict": ("Another tool already controls this GPU. Remove it first, so the two do not undo each other.",
                   "توجد أداة أخرى تتحكم في هذه البطاقة. أزلها أولًا حتى لا تتعارض الأداتان.",
                   "已有其他工具在控制此显卡。请先将其移除，以免互相冲突。",
                   "Otra herramienta ya controla esta GPU. Quítala antes para que no se deshagan los cambios entre sí."),
    "e_no_igpu_display": ("No screen is running on the integrated graphics, so isolating this GPU would leave you with a black screen. On a laptop, choose hybrid graphics in the BIOS. On a desktop, connect a monitor to the motherboard.",
                          "لا توجد شاشة تعمل على البطاقة المدمجة، وعزل هذه البطاقة سيؤدي إلى شاشة سوداء. في الحاسوب المحمول، اختر وضع الرسوميات الهجين من البيوس. وفي الحاسوب المكتبي، صِل الشاشة باللوحة الأم.",
                          "没有屏幕连接到集成显卡，隔离此显卡会导致黑屏。笔记本电脑请在 BIOS 中选择混合显卡模式；台式机请将显示器接到主板接口。",
                          "Ninguna pantalla usa los gráficos integrados, así que aislar esta GPU te dejaría con la pantalla en negro. En un portátil, elige gráficos híbridos en la BIOS. En un equipo de sobremesa, conecta un monitor a la placa base."),
    "e_xorg_conf": ("An X11 settings file forces the NVIDIA driver, so the desktop would not start without this GPU. Remove or rename that file first.",
                    "يوجد ملف إعدادات للشاشة يفرض استخدام برنامج تعريف إنفيديا، ولن يعمل سطح المكتب من دون هذه البطاقة. احذف الملف أو غيّر اسمه أولًا.",
                    "某个 X11 配置文件强制使用 NVIDIA 驱动，没有此显卡桌面将无法启动。请先删除或重命名该文件。",
                    "Un archivo de X11 obliga a usar el controlador NVIDIA y el escritorio no arrancaría sin esta GPU. Quítalo o cámbiale el nombre antes."),
    "e_no_iommu": ("GPU isolation (IOMMU) is off. Turn on VT-d (Intel) or IOMMU/SVM (AMD) in the BIOS and try again.",
                   "خاصية العزل (\u2068IOMMU\u2069) متوقفة. فعّل \u2068VT-d\u2069 لمعالجات إنتل، أو \u2068IOMMU/SVM\u2069 لمعالجات إيه إم دي من البيوس، ثم أعد المحاولة.",
                   "显卡隔离（IOMMU）未开启。请在 BIOS 中启用 VT-d（Intel）或 IOMMU/SVM（AMD）后重试。",
                   "El aislamiento (IOMMU) está desactivado. Activa VT-d (Intel) o IOMMU/SVM (AMD) en la BIOS e inténtalo de nuevo."),
    "e_iommu_shared": ("This GPU shares an isolation group with other devices, so it cannot be isolated safely. Another PCIe slot may help on a desktop.",
                       "تشترك هذه البطاقة في مجموعة عزل واحدة مع أجهزة أخرى، ولا يمكن عزلها بأمان. في الحاسوب المكتبي، قد يفيد تركيبها في منفذ آخر.",
                       "此显卡与其他设备同属一个隔离组，无法安全隔离。台式机可尝试更换 PCIe 插槽。",
                       "Esta GPU comparte grupo de aislamiento con otros dispositivos y no se puede aislar con seguridad. En un equipo de sobremesa puede ayudar otra ranura PCIe."),
    "e_no_driver": ("The NVIDIA driver is not installed for the kernel this computer will start. Install it first.",
                    "برنامج تعريف إنفيديا غير مثبّت لإصدار النواة الذي سيعمل به الجهاز. ثبّته أولًا.",
                    "即将启动的内核未安装 NVIDIA 驱动，请先安装。",
                    "El controlador NVIDIA no está instalado para el núcleo que va a arrancar. Instálalo antes."),
    "e_boot_space": ("There is not enough free space for the boot files.", "لا توجد مساحة كافية لملفات الإقلاع.", "启动文件的可用空间不足。", "No hay espacio suficiente para los archivos de arranque."),
    "e_initramfs": ("The boot files could not be prepared.", "تعذّر تجهيز ملفات الإقلاع.", "无法准备启动文件。", "No se pudieron preparar los archivos de arranque."),
    "e_grub": ("The boot menu could not be updated.", "تعذّر تحديث قائمة الإقلاع.", "无法更新启动菜单。", "No se pudo actualizar el menú de arranque."),
    "e_grub_verify": ("The boot menu did not come out as expected.", "جاءت قائمة الإقلاع على غير المتوقع.", "启动菜单与预期不符。", "El menú de arranque no quedó como se esperaba."),
    "e_winboat": ("WinBoat could not be updated. Check that Docker is running and try again.", "تعذّر تحديث إعدادات وين بوت. تأكد من أن خدمة دوكر تعمل، ثم أعد المحاولة.",
                  "无法更新 WinBoat。请确认 Docker 正在运行后重试。", "No se pudo actualizar WinBoat. Comprueba que Docker esté en marcha e inténtalo de nuevo."),
    "e_busy": ("An update or installation is running. Wait for it to finish and try again.", "يوجد تحديث أو تثبيت قيد التنفيذ. انتظر حتى ينتهي، ثم أعد المحاولة.",
               "正在进行更新或安装。请等待完成后重试。", "Hay una actualización o instalación en curso. Espera a que termine e inténtalo de nuevo."),
    "e_no_user": ("Open the app from your normal account.", "افتح البرنامج من حسابك المعتاد.", "请使用普通用户账户打开本应用。", "Abre la aplicación desde tu cuenta normal."),
    "e_rollback_failed": ("The switch failed and some changes could not be undone. Read the log before you restart.",
                          "فشل التبديل، وتعذّر التراجع عن بعض التغييرات. راجع السجل قبل إعادة التشغيل.",
                          "切换失败，部分更改未能撤销。请在重启前查看日志。",
                          "El cambio falló y algunas modificaciones no se pudieron deshacer. Lee el registro antes de reiniciar."),
    "e_unexpected": ("Something unexpected went wrong.", "حدث خطأ غير متوقع.", "发生意外错误。", "Se produjo un error inesperado."),
}


class Text:
    def __init__(self):
        self.choice = self.load()
        self.lang = self.choice if self.choice in LANGS else self.system()

    @staticmethod
    def load():
        try:
            with open(SETTINGS, encoding="utf-8") as f:
                return json.load(f).get("language", "auto")
        except (OSError, ValueError, AttributeError):
            return "auto"

    @staticmethod
    def system():
        for name in ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG"):
            value = os.environ.get(name, "")
            if value:
                code = value.split(":")[0][:2].lower()
                return code if code in LANGS else "en"
        return "en"

    def set(self, choice):
        self.choice = choice
        self.lang = choice if choice in LANGS else self.system()
        try:
            os.makedirs(os.path.dirname(SETTINGS), exist_ok=True)
            with open(SETTINGS, "w", encoding="utf-8") as f:
                json.dump({"language": choice}, f)
        except OSError:
            pass

    @property
    def rtl(self):
        return self.lang == "ar"

    def __call__(self, key, mode=None):
        text = T.get(key, T["e_unexpected"])[LANGS.index(self.lang)]
        return text.format(mode=T[mode][LANGS.index(self.lang)]) if mode else text

    def latin(self, text):
        """Keep a Latin fragment in one piece inside right-to-left text."""
        return "\u2068" + text + "\u2069" if self.rtl else text
