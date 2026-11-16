#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Build the zorn-spatial-output KernelSU module from the policy files on YOUR phone.
# Needs: adb (device connected, root via su), python3, zip.
set -e
SERIAL=${1:+-s $1}
OUT=build
rm -rf "$OUT"; mkdir -p "$OUT/module/files"
# Read the ROM's own policy. If this module is already active, its bind mount hides the original,
# so unmount it inside a private mount namespace (busybox from KernelSU or Magisk); the live mount stays.
POL=/vendor/etc/audio/sku_pineapple/audio_policy_configuration.xml
adb $SERIAL shell su -c "'
  for BB in /data/adb/ksu/bin/busybox /data/adb/magisk/busybox; do [ -x \$BB ] && break; done
  if grep -q \" $POL \" /proc/self/mounts && [ -x \"\$BB\" ]; then
    \$BB unshare -m --propagation private sh -c \"umount $POL && cat $POL\"
  else cat $POL; fi'" > "$OUT/rom_policy.xml"
adb $SERIAL shell su -c 'cat /odm/etc/audio/sku_pineapple_qssi/audio_policy_configuration.xml' > "$OUT/qssi_policy.xml"
python3 patch_policy.py "$OUT/rom_policy.xml" "$OUT/qssi_policy.xml" "$OUT/module/files/audio_policy_configuration.xml"
cp module/module.prop module/post-fs-data.sh "$OUT/module/"
(cd "$OUT/module" && zip -qr ../zorn-spatial-output.zip .)
echo "built $OUT/zorn-spatial-output.zip - install it in the KernelSU/Magisk app (or ksud module install) and reboot"
