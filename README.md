<p align="center">
  <a href="https://github.com/575700808/zephdesk/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-AGPL--3.0-blue.svg"/></a>
  <img src="https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20Android-blue.svg"/>
</p>

<p align="center">
  <img src="docs/zephdesk-logo.svg" width="96" alt="ZephDesk logo"/>
</p>
<p align="center">
  <h1 align="center">ZephDesk</h1>
  <p align="center">开源自托管远程桌面 —— 基于 RustDesk 1.5.5</p>
</p>

> **基于 [RustDesk](https://github.com/rustdesk/rustdesk) 1.5.5**（AGPL-3.0）。
> 本项目是 RustDesk 的下游分支（fork），做了品牌化命名与自建服务器相关定制。
> 原项目版权归 RustDesk 作者（Purslane Tech Pte. Ltd.）所有。

> **商标与非官方声明**：ZephDesk 是独立的下游分支，**与 RustDesk 官方（Purslane Tech Pte. Ltd.）
> 没有任何隶属、合作或背书关系**。本项目中出现的 "RustDesk" 仅用于说明来源（描述性引用），
> "RustDesk" 商标归其权利所有人所有。ZephDesk 是其自身的名称，不代表官方产品。

> ⚠️ **您正在浏览 `preview`（前瞻版）分支** —— 阶段 2 实验性功能先行，**未合入 `main`**，请勿用于生产。
> 稳定版功能与说明请看 [main 分支](https://github.com/575700808/zephdesk/tree/main)。

## 这是什么

ZephDesk 是一个**自托管远程桌面**客户端：用你自己的 ID/中继/API 服务器，
不依赖任何第三方云服务。数据完全在你自己手里。

- 基于 RustDesk 1.5.5（Rust + Flutter）
- 可对接自建服务器（hbbs / hbbr / API）
- 名称/图标/配置已品牌化为 **ZephDesk**

## 主要定制（相对上游）

| 项 | 上游 RustDesk | 本项目 |
|---|---|---|
| 应用名 `APP_NAME` | RustDesk | **ZephDesk** |
| 组织 ID `ORG` | com.carriez | **kg.us.zeph** |
| Windows 产品名 | RustDesk | **ZephDesk** |
| Windows 公司名 | Purslane Tech Pte. Ltd. | **Zeph** |

## 🧪 前瞻功能：硬件详情上报（阶段 2）

客户端 `sysinfo` 心跳在原有字段（CPU / 内存 / 操作系统 / 主机名 / 用户名）基础上，新增 4 个硬件详情字段：

| 字段 | 内容 | 示例 |
|---|---|---|
| `mac` | 已启用网卡的 MAC 地址（多网卡分号分隔） | `Ethernet=AA-BB-CC-DD-EE-FF;Wi-Fi=11-22-33-44-55-66` |
| `board` | 主板厂商 + 型号 | `Micro-Star International B850 GAMING PLUS WIFI` |
| `disks` | 硬盘型号 + 容量（多盘分号分隔） | `WD Blue SN580 1TB;WDC WD20EZRX 2TB` |
| `gpu` | 显卡名称（多卡分号分隔） | `NVIDIA GeForce RTX 5070;AMD Radeon Graphics` |

### 平台支持矩阵

| 平台 | mac | 主板 | 硬盘 | 显卡 | 采集方式 |
|---|---|---|---|---|---|
| Windows | ✅ | ✅ 厂商+型号 | ✅ 型号 | ✅ | PowerShell CIM（Win32_*） |
| Linux | ✅ 网卡名=MAC | ✅ vendor+name | ✅ 型号+容量 | ✅ lspci | /sys + 命令行 |
| macOS | ⏳ TODO | ⏳ TODO | ⏳ TODO | ⏳ TODO | 计划走 system_profiler |
| Android | ❌ 系统限制 | ⏳ Build.BOARD | ⚠️ 仅容量 | ✅ GPU renderer | Android 10+ 拿不到真实 MAC |

> 心跳示例（节选）：
> ```json
> {
>   "hostname": "thinkbook-14",
>   "os": "windows / Windows 11 Pro",
>   "cpu": "Intel i5-1135G7, 2.42GHz, 8/12 cores",
>   "memory": "23.79GB",
>   "mac": "Ethernet=AA-BB-CC-DD-EE-FF;Wi-Fi=11-22-33-44-55-66",
>   "board": "LENOVO LNVNB161216",
>   "disks": "WD Blue SN580 1TB;WDC WD20EZRX 2TB",
>   "gpu": "Intel Iris Xe Graphics;NVIDIA GeForce RTX 3050"
> }
> ```

### 路线图

- [x] 客户端采集器（Windows / Linux 全量；macOS / Android 部分受限）
- [ ] 服务端入库：peers 表加列（mac/board/disks/gpu）+ sysinfo 接口收字段
- [ ] Console 设备详情抽屉展示
- [ ] 全平台构建验证（GitHub Actions）
- [ ] 合并回 `main`，随版本发布

### 分支说明

- 基于 `main`（b2b0b63）拉出，只叠加阶段 2 改动
- 测试：GitHub Actions 构建本分支，或本地 `cargo build`
- `main` 分支已上线的阶段 1 内容（设备管理改版、Web Client 直连、组织架构下架等）不在本分支重复说明

## 对接自建服务器

客户端可通过以下三种方式使用自建服务器：

1. **自定义配置字符串**（`--config <字符串>`）
2. **custom.txt**（放在 exe 同目录）
3. **重命名 exe**：`rustdesk-host=你的服务器,key=你的公钥,api=https://...,  .exe`

服务器配置项：
- **ID Server**：`<hbbs 主机>:21116`
- **Relay Server**：`<hbbr 主机>:21117`
- **API Server**：`https://<api 主机>:21114`
- **Key**：服务器公钥（`id_ed25519.pub`）

## 构建

### Windows（需要 VS Build Tools + Rust + Flutter + vcpkg）

```powershell
# 环境变量
$env:RUSTUP_HOME = "C:\Users\Administrator\.rustup"
$env:CARGO_HOME = "C:\Users\Administrator\.cargo"
$env:VCPKG_ROOT = "C:\vcpkg"
$env:LIBCLANG_PATH = "C:\Program Files\LLVM\bin"

cd <源码目录>
cargo build --release
# 产物: target\release\rustdesk.exe / librustdesk.dll / naming.exe / service.exe
```

### 完整打包（Flutter GUI）

```bash
python build.py --flutter --hwcodec
```

## 许可证

本项目沿用上游 **AGPL-3.0** 许可证（见 [LICENSE](LICENSE)）。
基于 RustDesk（Copyright © 2026 Purslane Tech Pte. Ltd.）。


## 近期增强（2027-01）

- 硬件上报：网卡（型号/IP/掩码/网关/MAC）、CPU/内存/主板/硬盘/显卡，过滤虚拟网卡
- 审计补报：连接关闭带 conn_id/peer_id/close_time（服务端时长统计），文件传输两端路径（主控侧 local/remote path）
- 登录上报规范化：client_type 统一 app，平台按设备注册信息识别
- 平台图标资产补齐（win/linux/mac/android SVG）
- 全平台构建：Windows x64/arm64、Linux x86/armv7/riscv64、macOS、Android APK（GitHub Actions 30 assets）
