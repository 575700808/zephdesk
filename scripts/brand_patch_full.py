#!/usr/bin/env python3
"""ZephDesk 品牌补丁（完整版）—— 把源码树里的 rustdesk 标识改成品牌名。

Usage: brand_patch_full.py <src_dir> [display_name]

改动范围（用户可见层）：
  - Cargo.toml: package name / description
  - build.py: 包内路径 / 资源名 / 包 control 元数据 / 可执行文件名
  - res/DEBIAN/*: 安装脚本里的路径
  - res/rustdesk.desktop / rustdesk-link.desktop / rustdesk.service → 改名+内容
  - 源码里遗留的旧品牌常量 FreedomDesk → display_name

不改：
  - librustdesk.so（dart/C++ 硬编码引用）
  - src/ 里 "RustDesk" 的字符串比较逻辑（lang.rs 的显示名替换机制依赖它）
"""
import os
import re
import sys


def load(p):
    with open(p, "r", encoding="utf-8", errors="surrogateescape") as f:
        return f.read()


def save(p, s):
    with open(p, "w", encoding="utf-8", errors="surrogateescape") as f:
        f.write(s)


def main():
    src = sys.argv[1].rstrip("/")
    display = sys.argv[2] if len(sys.argv) > 2 else "ZephDesk"
    slug = re.sub(r"[^a-z0-9]+", "", display.lower()) or "zephdesk"
    if slug == "rustdesk":
        print("[brand] already rustdesk; skip")
        return 0

    changed = []

    # 1) Cargo.toml —— package name / description / ProductName
    p = os.path.join(src, "Cargo.toml")
    if os.path.isfile(p):
        s = load(p)
        s2 = re.sub(r'^(name\s*=\s*)"rustdesk"',
                    lambda m: m.group(1) + '"%s"' % slug, s, count=1, flags=re.M)
        s2 = s2.replace('description = "RustDesk Remote Desktop"',
                        'description = "%s Remote Desktop"' % display)
        s2 = s2.replace('ProductName = "RustDesk"', 'ProductName = "%s"' % display)
        s2 = s2.replace('FileDescription = "RustDesk Remote Desktop"',
                        'FileDescription = "%s Remote Desktop"' % display)
        s2 = s2.replace('default-run = "rustdesk"', 'default-run = "%s"' % slug)
        if s2 != s:
            save(p, s2)
            changed.append("Cargo.toml")

    # 2) build.py —— 包内路径 / 资源名 / control 元数据 / 可执行文件名
    p = os.path.join(src, "build.py")
    if os.path.isfile(p):
        s = load(p)
        for a, b in (
            ("usr/share/rustdesk", "usr/share/" + slug),
            ("usr/bin/rustdesk", "usr/bin/" + slug),
            ("res/rustdesk.desktop", "res/%s.desktop" % slug),
            ("res/rustdesk-link.desktop", "res/%s-link.desktop" % slug),
            ("res/rustdesk.service", "res/%s.service" % slug),
            ("tmpdeb/usr/share/applications/rustdesk.desktop",
             "tmpdeb/usr/share/applications/%s.desktop" % slug),
            ("tmpdeb/usr/share/applications/rustdesk-link.desktop",
             "tmpdeb/usr/share/applications/%s-link.desktop" % slug),
            ("apps/rustdesk.png", "apps/%s.png" % slug),
            ("apps/rustdesk.svg", "apps/%s.svg" % slug),
            ("systemd/rustdesk.service", "systemd/%s.service" % slug),
            ("Package: rustdesk", "Package: " + slug),
            ("Maintainer: rustdesk <info@rustdesk.com>",
             "Maintainer: %s" % display),
            ("Homepage: https://rustdesk.com",
             "Homepage: https://github.com/575700808/zephdesk"),
            ("Conflicts: rustdesk-unattended-wayland",
             "Conflicts: %s-unattended-wayland" % slug),
            ("Replaces: rustdesk-unattended-wayland",
             "Replaces: %s-unattended-wayland" % slug),
            ("dpkg-deb -b tmpdeb rustdesk.deb;",
             "dpkg-deb -b tmpdeb %s.deb;" % slug),
            ("os.rename('rustdesk.deb', '../rustdesk-%s.deb' % version)",
             "os.rename('" + slug + ".deb', '../" + slug + "-%s.deb' % version)"),
            ("hbb_name = 'rustdesk'", "hbb_name = '" + slug + "'"),
            ("/rustdesk.exe')", "/%s.exe')" % slug),
            ("usr/share/zephdesk/rustdesk", "usr/share/zephdesk/" + slug),
            # mv 那条只移动到目录，文件名仍是旧名 —— 补成真正的 zephdesk
            ("mv tmpdeb/usr/bin/%s tmpdeb/usr/share/%s/')" % (slug, slug),
             "mv tmpdeb/usr/bin/%s tmpdeb/usr/share/%s/%s')" % (slug, slug, slug)),
        ):
            s = s.replace(a, b)
        if s != load(p):
            save(p, s)
            changed.append("build.py")

    # 2.5) flutter/{linux,windows}/CMakeLists.txt —— flutter build 产出的可执行文件名
    for plat in ("linux", "windows"):
        p = os.path.join(src, "flutter", plat, "CMakeLists.txt")
        if os.path.isfile(p):
            s = load(p)
            s2 = s.replace('set(BINARY_NAME "rustdesk")', 'set(BINARY_NAME "%s")' % slug)
            if s2 != s:
                save(p, s2)
                changed.append("flutter/%s/CMakeLists.txt" % plat)

    # 3) res/DEBIAN/*
    d = os.path.join(src, "res", "DEBIAN")
    if os.path.isdir(d):
        for fn in os.listdir(d):
            fp = os.path.join(d, fn)
            if not os.path.isfile(fp):
                continue
            s = load(fp)
            s2 = s.replace("rustdesk", slug)
            if s2 != s:
                save(fp, s2)
                changed.append("res/DEBIAN/" + fn)

    # 3.5) res/*.spec —— rpm 包名 / 安装路径 / 文件清单
    for fn in ("rpm.spec", "rpm-flutter.spec", "rpm-suse.spec", "rpm-flutter-suse.spec"):
        fp = os.path.join(src, "res", fn)
        if not os.path.isfile(fp):
            continue
        s = load(fp)
        s2 = s.replace("rustdesk", slug).replace("RustDesk", display)
        # /usr/lib/rustdesk 是 dlopen 硬编码路径，必须保留
        s2 = s2.replace("/usr/lib/%s" % slug, "/usr/lib/rustdesk")
        # URL 换成真实仓库；Vendor 去掉假邮箱
        s2 = s2.replace("https://zephdesk.com", "https://github.com/575700808/zephdesk")
        s2 = s2.replace("Vendor:     %s <info@%s.com>" % (slug, slug), "Vendor:     %s" % display)
        if s2 != s:
            save(fp, s2)
            changed.append("res/" + fn)

    # 4) desktop / service —— 内容替换 + 改名
    for old, new in (("rustdesk.desktop", "%s.desktop" % slug),
                     ("rustdesk-link.desktop", "%s-link.desktop" % slug),
                     ("rustdesk.service", "%s.service" % slug)):
        op = os.path.join(src, "res", old)
        np_ = os.path.join(src, "res", new)
        if os.path.isfile(op):
            s = load(op)
            s2 = s.replace("RustDesk", display).replace("rustdesk", slug)
            save(np_, s2)
            if os.path.abspath(op) != os.path.abspath(np_):
                os.remove(op)
            changed.append("res/" + new)

    # 4.5) Dart 侧引用了 flutter_rust_bridge 生成的类名（跟着 Cargo package name 变）
    #     RustdeskImpl -> <Slug>Impl，Rustdesk -> <Slug>
    cap = slug.capitalize()  # zephdesk -> Zephdesk
    for root, _dirs, files in os.walk(os.path.join(src, "flutter", "lib")):
        for fn in files:
            if not fn.endswith(".dart"):
                continue
            fp = os.path.join(root, fn)
            if fn == "generated_bridge.dart":
                # bridge 产物：如果存在就一起改，保证 native_model.dart 的引用能对上
                s_ = load(fp)
                s2 = s_.replace("RustdeskImpl", cap + "Impl").replace("Rustdesk", cap)
                if s2 != s_:
                    save(fp, s2)
                    changed.append(os.path.relpath(fp, src))
                continue
            if os.path.basename(root) == "web":
                continue  # web 端自有的 RustdeskImpl 实现，不跟 bridge 走
            s_ = load(fp)
            s2 = s_.replace("RustdeskImpl", cap + "Impl").replace("Rustdesk", cap)
            if s2 != s_:
                save(fp, s2)
                changed.append(os.path.relpath(fp, src))

    # 4.9) i18n 界面文案：src/lang/*.rs 里的 RustDesk -> 品牌名
    #      例如 powered_by_me = "由 RustDesk 提供支持" -> "由 ZephDesk 提供支持"
    lang_dir = os.path.join(src, "src", "lang")
    if os.path.isdir(lang_dir):
        for fn in os.listdir(lang_dir):
            if not fn.endswith(".rs"):
                continue
            fp = os.path.join(lang_dir, fn)
            s = load(fp)
            if "RustDesk" in s:
                save(fp, s.replace("RustDesk", display))
                changed.append(os.path.relpath(fp, src))

    # 5) 源码里遗留的旧品牌常量 FreedomDesk
    for base in (os.path.join(src, "src"),
                 os.path.join(src, "libs", "hbb_common", "src")):
        if not os.path.isdir(base):
            continue
        for root, _dirs, files in os.walk(base):
            for fn in files:
                if not fn.endswith(".rs"):
                    continue
                fp = os.path.join(root, fn)
                s = load(fp)
                if "FreedomDesk" in s:
                    save(fp, s.replace("FreedomDesk", display))
                    changed.append(os.path.relpath(fp, src))

    print("[brand] %s -> %s (slug=%s); %d files changed" % ("rustdesk", display, slug, len(changed)))
    for c in changed:
        print("[brand]  -", c)
    return 0


if __name__ == "__main__":
    sys.exit(main())
