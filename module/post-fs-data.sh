#!/system/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Bind-mount the patched audio policy over the ROM's copy before audioserver starts.
# KernelSU 3 without a metamodule doesn't mount a module's system/ tree, so do this one file here.
MODDIR=${0%/*}
SRC="$MODDIR/files/audio_policy_configuration.xml"
DST=/vendor/etc/audio/sku_pineapple/audio_policy_configuration.xml
[ -f "$SRC" ] && [ -f "$DST" ] || exit 0
chcon u:object_r:vendor_configs_file:s0 "$SRC"
chmod 0644 "$SRC"
mount --bind "$SRC" "$DST" && echo "zorn-spatial-output: bound $DST" > /dev/kmsg
