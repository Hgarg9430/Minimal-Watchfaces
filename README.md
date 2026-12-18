# Harsh Watchfaces — for all round Wear OS watches

Seven minimal watch faces for round-dial Wear OS watches, built with the
**Watch Face Format (WFF)** — native, declarative, no code running on the watch,
so they are as light on battery as a stock face.

![Demo](demo.mp4)

## Design philosophy

- **Pure black `#000000`** everywhere. On an AMOLED display those pixels are
  fully off — maximum contrast, minimum battery.
- **Minimal on purpose.** No complication clutter: time, date, and one accent.
- **Smooth 60 fps sweep.** The second hand and seconds arcs glide continuously
  (WFF `Animation`, linear, 60 fps) instead of ticking once per second.
- **Always-on friendly.** In ambient/AOD mode each face strips down to just
  hands (analog) or time (digital) plus the date, at full brightness on black.
- **Professional palette.** White on black with muted steel-blue accents, or
  fully monochrome grey variants for a quieter look.

## The faces

| Face | Preview | Style | Accent |
|---|---|---|---|
| **Harsh Minimal** | ![Harsh Minimal](previews/harsh-minimal.png) | Analog, white numerals 1–12, slim capsule hands, date below centre | Steel blue |
| **Harsh Mono** | ![Harsh Mono](previews/harsh-mono.png) | Same analog design, zero colour | Grey |
| **Harsh Digital** | ![Harsh Digital](previews/harsh-digital.png) | Bold stacked digital time, seconds arc sweeping the edge | Steel blue |
| **Harsh Digital C** | ![Harsh Digital C](previews/harsh-digital-c.png) | Centred digital time, fading comet-tail seconds arc | Steel blue |
| **Harsh Digital Mono** | ![Harsh Digital Mono](previews/harsh-digital-mono.png) | Centred digital time, fading comet-tail arc, zero colour | White/grey |
| **Harsh Pac** | ![Harsh Pac](previews/harsh-pac.png) | Centred digital time, Pac-Man eats a 60-dot ring over one minute; dots respawn each minute | Steel blue |
| **Harsh Pac Mono** | ![Harsh Pac Mono](previews/harsh-pac-mono.png) | Same Pac-Man dot-ring loop, zero colour | White/grey |

Digital faces use the embedded **Nunito Black** font — thick, rounded numerals
with soft curves. Analog numerals are native vector text, crisp at any size.
The date updates automatically at midnight on every face.

## Install (sideload over Wi-Fi ADB)

Prebuilt APKs are in [`apks/`](apks/).

1. On the watch: **Settings → Developer options → Wireless debugging ON**.
   Note the IP:port shown on the main Wireless debugging screen.
   Keep Bluetooth OFF while connecting, screen awake, same Wi-Fi as your PC.
2. On your PC, in the `platform-tools` folder:

   ```
   .\adb disconnect
   .\adb connect <IP:port from watch>
   .\adb devices
   .\adb install -r HarshMinimal.apk
   ```

   `adb devices` must list the watch exactly once. Repeat `adb install -r`
   for each face you want — they coexist, install as many as you like.
3. On the watch: **long-press the current face** → swipe to the new face →
   tap to apply. (Sideloaded faces may need one watch restart to appear.)
4. Turn Wireless debugging OFF afterwards and Bluetooth back ON.

## Uninstall

```
.\adb uninstall com.harsh.minimal.watchface
.\adb uninstall com.harsh.mono.watchface
.\adb uninstall com.harsh.digital.watchface
.\adb uninstall com.harsh.digitalcenter.watchface
.\adb uninstall com.harsh.digitalmono.watchface
.\adb uninstall com.harsh.pac.watchface
.\adb uninstall com.harsh.pacmono.watchface
```

## Build from source

Each face's source lives in [`src/`](src/), one folder per face:
`src/AndroidManifest.xml`, `src/res/raw/watchface.xml` (the WFF scene),
`gen_assets.py` (regenerates dial/hand/comet artwork), and `build.sh`.

`build.sh` expects a local `tools/` folder with a JDK/JRE, Android
build-tools 35 (`aapt2`, `zipalign`, `apksigner`), the Android 35 platform
`android.jar`, and Google's `wff-validator.jar`. It regenerates assets,
validates the watch face with the official WFF validator, compiles, aligns
and debug-signs the APK. The debug keystore is generated locally on first
build and is **not** part of this repository.

## Compatibility

- **Any round-dial Wear OS 4+ watch** — Samsung Galaxy Watch4/5/6/7,
  Google Pixel Watch 1/2/3, and other round Wear OS watches. The only gate
  is `minSdk 33` (Wear OS 4); there are no device- or brand-specific
  restrictions in the manifests.
- Faces are designed on a 450×450 canvas; Wear OS scales the whole scene
  to your watch's round display automatically. Baked bitmap artwork
  (dial ticks, hands, comet arc) is supplied at 3–4× resolution, so it
  stays sharp when scaled up or down; numerals and digital time are native
  vector text / embedded font and render crisply at any size.
- Square/rectangular watches are not the target — the round scene will
  letterbox/scale to fit.
- WFF format v1, resource-only APKs (`hasCode=false`).
- Raise-to-wake can be hit-and-miss with sideloaded faces on some Samsung
  firmware; stock faces are unaffected.

## License

MIT © Harsh Garg. Nunito font is licensed under the SIL Open Font License
(see `NUNITO_LICENSE.txt` in the digital face folders).

Pac-Man is a trademark of Bandai Namco. The Pac faces are a personal,
non-commercial fan tribute and are not affiliated with or endorsed by
Bandai Namco.
