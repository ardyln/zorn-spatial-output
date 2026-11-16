# zorn-spatial-output

A KernelSU module that makes **Android's Spatializer (Dolby spatial audio) work on the
POCO F7 Pro / Redmi K80 (`zorn`) under AOSP-based ROMs**. It was developed and tested on
Lunaris.

Without it, Dolby Atmos music (e.g. Apple Music) is decoded, then folded down to plain stereo.
The "Spatial audio" toggle and the Dolby app's virtualizer make no audible difference.

## The problem

Android only spatializes audio if the audio policy has an output with the
`AUDIO_OUTPUT_FLAG_SPATIALIZER` flag. At boot, `audioserver` logs:

```
Spatializer: init(): No Spatializer found
```

- **The ROM's policy has no spatializer output.** The ROM loads
  `/vendor/etc/audio/sku_pineapple/audio_policy_configuration.xml`, which has none.
- **Xiaomi's own policy does.** HyperOS loads
  `/odm/etc/audio/sku_pineapple_qssi/audio_policy_configuration.xml`, which ships on the
  same phone. It has a `spatial output` mixPort, routed to the speaker, wired, USB, HDMI,
  BT SCO and BT A2DP.
- **Everything else is already on the phone:** Dolby's spatializer effect
  (`libswspatializer.so`, UUID `ccd4cf09-…`) and its tuning (`dax-default-spatializer.xml`).
  It just never gets an output to run on.

## The fix

`patch_policy.py` copies Xiaomi's `spatial output` mixPort into the ROM's policy. It adds
`spatial output` to the sources of every route that has it in Xiaomi's file. A route that
doesn't exist in the ROM's policy is skipped (`BT BLE Out` on Lunaris). The module then
bind-mounts the patched file over the ROM's copy in `post-fs-data`, before `audioserver`
starts.

The module doesn't use a `system/` overlay, because KernelSU without a metamodule doesn't mount
a module's `system/` tree. A single bind mount works on any KernelSU or Magisk setup.

### Verified result

Tested with Apple Music and REDMI Buds 8 Pro over Bluetooth:

- **Spatializer available:** `dumpsys media.audio_policy` shows `Supported levels: [NONE MULTICHANNEL]`,
  and `dumpsys audio` shows `supports binaural:true`.
- **Atmos arrives as 7.1.4:** with Spatial audio switched on in the Buds' Bluetooth settings,
  Apple Music's Atmos tracks play as channel mask `0x2D63F` (7.1.4) on a `SPATIALIZER` output thread to A2DP.
- **Dolby renders it:** the `DAP_Spatializer` effect renders binaural stereo.

**No head tracking:** Android reports `headtracker available:false`.

## Build and install

You need: a rooted phone (KernelSU or Magisk) connected over adb, `python3` and `zip`.

```sh
./build.sh                # or ./build.sh <adb-serial>
```

`build.sh` reads both policy files **from your own phone**, so the module always matches your
ROM's current policy. It then patches them and writes `build/zorn-spatial-output.zip`.

To install it, use the KernelSU (or Magisk) app, or run
`adb push build/zorn-spatial-output.zip /sdcard/` and then
`adb shell su -c '/data/adb/ksud module install /sdcard/zorn-spatial-output.zip'`. Then reboot.

Then turn on **Settings → Connected devices → (your headphones) → Spatial audio**.

**After a ROM update, rebuild the module**, in case the ROM's policy file changed.

### Check it worked

```sh
adb shell dumpsys media.audio_policy | grep -A1 '^ Spatializer:'
adb shell dumpsys media.audio_flinger | grep 'SPATIALIZER'     # while music plays
```

## Undo

Disable or remove the module, then reboot. Nothing on `/vendor` is modified; the bind mount
disappears on reboot.

## Notes

- **This is a ROM bug,** best fixed upstream by shipping the stock spatial output in the ROM's
  audio policy. The module is a stopgap until then.
- **The Dolby app's "surround virtualizer" is a different feature,** which this module doesn't
  change. It's disabled in every DAX profile here, so it does nothing either way.
- **The repo contains only scripts.** The policy files come from your own device at build time.

## Sister project

For the OnePlus Pad 2 (same SoC, different problem: missing OnePlus spatializer, stereo-only
Dolby decoder, no A2DP offload), see
[pad2-spatial-audio](https://github.com/ardyln/pad2-spatial-audio).

## License

GPL-3.0-or-later. See [LICENSE](LICENSE).
