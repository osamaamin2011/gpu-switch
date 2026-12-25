#!/bin/sh
# Builds dist/gpu-switch_<version>_all.deb. Needs dpkg-deb.
set -e
cd "$(dirname "$0")"
version=$(sed -n 's/^Version: //p' package/DEBIAN/control)
find package -name __pycache__ -prune -exec rm -r {} +
mkdir -p dist
chmod 755 package/DEBIAN/prerm package/DEBIAN/postrm package/usr/bin/gpu-switch package/usr/lib/gpu-switch/gpu-switch-helper
dpkg-deb --root-owner-group -Zxz --build package "dist/gpu-switch_${version}_all.deb"
