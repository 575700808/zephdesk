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
