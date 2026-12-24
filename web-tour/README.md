# 漫游广外南 · Three.js 网页版

从广外南校正门出发，步行穿过教学区、湖畔和体育区，也可以经地下通道前往生活区。基于[大学城校区 V1.0 室外场景](https://github.com/AKTGENSHIN/GDUFS_University_Town_Campus_3D_Model/releases/tag/V1.0)，保留原版模型。网页只有室外游览，建筑内部未开放。

## 在已经构建好资源的电脑上使用

| 用途 | 操作 |
|---|---|
| 自己游览 | 双击 [启动网页.cmd](启动网页.cmd)。服务在后台运行，浏览器打开 [本机首页](http://127.0.0.1:8787/) |
| 邀请同学 | 双击 [分享给同学.cmd](分享给同学.cmd)。分享页显示临时 HTTPS 链接和二维码。复制链接或发送同目录的“漫游广外南-扫码游览.png” |
| 同一局域网 | 使用启动时列出的局域网地址。两台设备需能相互访问，部分无线网络会隔离客户端 |
| 结束访问 | 双击 [停止网页.cmd](停止网页.cmd)，停止当前目录创建的分享进程和网页服务 |

网页运行在这台电脑上。分享期间请保持开机、联网并避免休眠。关闭浏览器标签不会停止服务。请通过 HTTP 或 HTTPS 打开页面，直接双击 index.html 会受浏览器的模块加载限制。

外网分享通过 [Cloudflare Quick Tunnels](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/) 中转，适合临时体验。任何获得链接的人都能读取页面及其模型分块，无需账号。不要在 public 中添加私人资料。重新运行分享脚本会优先复用仍在运行的分享进程。关机或结束分享后，旧地址与二维码会失效，下次请发送新生成的链接。临时网址、二维码、隧道工具和日志都只留在本机。

## 漫游操作

| 操作 | 电脑 | 手机 |
|---|---|---|
| 移动 | W A S D 或方向键，按住 Shift 快走 | 左下角摇杆，推到外圈快走 |
| 环视 | 拖动鼠标，或单击场景锁定视角，Esc 释放 | 右侧滑动，可同时移动 |
| 选择目的地 | M 或点击地图，Q / E 切换地点，R 回到附近站点 | 点右上地图、圆形小地图或左右箭头 |
| 显示 | F 切换全屏，H 隐藏或显示界面 | 支持全屏的浏览器可点全屏图标 |

地图列出正门、红砖步道、图书馆、凤鸣会堂、语心湖畔、石桥、博学楼钟楼、校办公楼、主体育场、北苑宿舍、学生活动中心和贝岗街景。也可以点地图上的道路选择落脚点。正门前方有校名石，请从两侧绕行。石桥机位面向湖面，先转向桥头再沿桥行走。

## 重新构建网页

在仓库克隆中，需要先构建资源。构建环境为 Windows、Blender 5.3.1、Node.js 22 和已安装的 Chrome，访客只需支持 WebGL 2 的浏览器。把 Release 附件放在仓库的 `成果/广外大学城校区-场景-V1.0.blend`。源文件大小为 133,172,638 字节，SHA-256 为 `ede0233575a4536c8449301477410682a1ab15f5db47786d520a2404165e1bd5`。

以下 PowerShell 命令在 web-tour 目录执行，按实际安装位置调整 Blender 路径。构建时先停止正在使用旧资源的服务。

```powershell
npm.cmd ci --ignore-scripts
$blender = 'D:\blender\blender.exe'
$scene = '..\成果\广外大学城校区-场景-V1.0.blend'
& $blender -b --factory-startup --disable-autoexec $scene --python-exit-code 1 -P tools/export.py
& $blender -b --factory-startup --disable-autoexec $scene --python-exit-code 1 -P tools/walk.py
npm.cmd run assets
npm.cmd run bake
node server.mjs --start --lan
npm.cmd test
```

本机和局域网服务只依赖 Node.js 与已构建的 public。需要外网分享时，另备 [cloudflared 2026.12.2 Windows amd64](https://github.com/cloudflare/cloudflared/releases/tag/2026.12.2)，存为 `.work/cloudflared.exe`。分享脚本按该版本的 GitHub 附件 SHA-256 核对文件。升级时应另查新版本官方校验值。服务仅提供 public 内指定类型的静态文件，支持 GET、HEAD 和 gzip。进程控制通过本机管道完成。

## 数据与验证范围

- [导出脚本](tools/export.py) 只读打开 V1.0，读取 9,031 个可见网格对象。场景按 112 米分区，导出 182 个建筑与地形分块和 62 份重复物体原型。网页省略部分装饰性倒角，近处保留植被网格，远处植物由实际树模烘焙。Three.js 和纹理随本地服务一起提供。
- [步行数据](tools/walk.py) 采用 25 厘米水平采样、5 厘米高度精度，地下双洞与路面分别处理。图书馆门前台阶末端的台基重叠造成约 59 厘米高度突变，仅对行走高度做了平滑。细栏杆、植被、台阶和坡岸仍可能有轻微穿插或悬浮。地图与漫游场景均含估算，不作实地导航。
- [自动测试](tools/test.mjs) 核对网格包围盒与三角面数、12 个落脚点、正门至图书馆路线及三座桥往返。浏览器测试包含键鼠、地图、全屏、双点触摸和横竖屏。使用本机 Chrome 模拟手机，未覆盖所有实体手机和校园网环境。可用 `node tools/test.mjs https://你的临时域名/` 另测外网入口。
- 保留[植被与影像来源](public/credits.txt)和 Three.js 的 MIT 许可。Valery.Li 的 [Chinese Banyan (Ficus Microcarpa)](https://sketchfab.com/3d-models/chinese-banyan-ficus-microcarpa-2a0dbcdf8f5d48f5ad79987c7a8170ce) 依 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 使用和改编，修改网格、UV、材质、叶色、尺寸和摆放，并烘焙为远景贴图。
