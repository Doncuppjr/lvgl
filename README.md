# GX12 F407 headless LVGL text regression

Run python3 analyze.py with assertions enabled to validate the saved hardware signatures against host.txt and regenerate timing.csv and mixer.csv. Positive savings means less time than the named baseline. Values are wall time in microseconds. No images for flashing are included.

Stock LVGL sources are pinned in each LVGL file (remove lvgl- for Git SHA), EdgeTX diagnostic revision in COMMIT. ARM GCC 14.2.1 -O3, software RGB565, 480x272, partial buffer 16 rows. No physical colour display transfer or external SDRAM simulation. The stock master and stable captures are from the original A/B. The two new runs use exactly that pinned master revision with separate patches. Each build uses the existing GX12 mixer configuration. Controls are monochrome captures before and after five sweeps. Each sweep contains eight 16-frame blocks. Skip first four per block including two full hash frames. Remaining frames use sampled signatures. The five-sweep host RGB565 streams matched byte for byte with SHA256 1fe29e9bb0c400299bfa18fca021db1dfc9161f470b65276e5869c77204e8c4e.

[Results](RESULTS.md) · [EdgeTX diagnostic checkout and dependencies](https://github.com/Doncuppjr/edgetx/tree/f43f2d6c70f7e0bbfbd966f9cf64a5058f73d065/tools/bench)

## Rebuild on Linux

Start in this results directory. Use a fresh build directory for each reproduction. The host comparisons need GCC, GNU make utilities, patch and Python 3. Firmware also requires the EdgeTX build dependencies and ARM GNU 14.2.Rel1 on PATH.

    export PKG="$PWD"
    export R=/absolute/path/to/edgetx
    test "$(git -C "$R" rev-parse HEAD)" = "$(cat master/COMMIT)" || exit 1
    mkdir -p "$PKG/build" && cd "$PKG/build"
    cp "$PKG"/{compile,link,host5,scene.c,config.h,host.txt} .
    for v in stable master; do
        id=$(sed 's/^lvgl-//' "$PKG/$v/LVGL")
        curl -fLsS "https://codeload.github.com/lvgl/lvgl/tar.gz/$id" | tar xz || exit 1
    done

The commands above prepare the following layout.

Use paths without spaces. For a host-only run omit both ARM compile/link and TILES lines in each loop, and skip the EdgeTX checkout check.

    for args in '2d4 master 10' 'a57 stable 9'; do
      set -- $args
      bash host5 "$@" || exit 1
      bash compile "$@" && bash link "$@" || exit 1
      TILES="$PWD/$2/tiles.a" bash "$R/tools/bench/build.sh" gx12-tiles "$PWD/build-$2" || exit 1
    done
    cmp host-master/frame host-stable/frame
    cmp host-stable/sums host.txt

Copy host.txt from the results package for the last comparison. Use the diagnostic bench GX12 native USB/BIN workflow only on a prepared GX12. Verify revision, loader and app CRC before collecting. In USB CLI issue mono start once, mono tiles five times, mono start once. After each command wait at least 6.8 seconds then save mono read output once ready under the corresponding filename in a new results directory. Preserve sweep order and start each build with a fresh boot. Keep original captures separate.

## Isolate the changes

glyph.patch specializes the two CPU A8 glyph mappings. tight.patch includes that change and expands packed plain A4 to tight A8 in a single loop. Apply each independently to clean master. These are experimental patches for this exact commit. The mapping helper exposes only the fields these callers use. Custom interfaces keep their callbacks. Neither patch targets the stable PR.

From the clean build directory above, set PKG to the absolute path of the unpacked results. Run the following in Bash after building both stock versions. Keep host.txt in the build directory.

    mkdir variants
    cp compile link host5 scene.c config.h "$PKG/masks.c" "$PKG/check-masks" variants/
    cd variants
    for tag in glyph tight; do
        cp -a ../lvgl-2d4* . || exit 1
        patch -d "$(echo lvgl-2d4*)" -p1 < "$PKG/$tag.patch" || exit 1
        bash host5 2d4 "$tag" 10 || exit 1
        cmp "host-$tag/frame" ../host-master/frame || exit 1
        cmp "host-$tag/sums" ../host.txt || exit 1
        bash compile 2d4 "$tag" && bash link 2d4 "$tag" 10 || exit 1
        TILES="$PWD/$tag/tiles.a" bash "$R/tools/bench/build.sh" gx12-tiles "$PWD/build-$tag" || exit 1
        mv lvgl-2d4* "tested-$tag"
    done
    mv tested-tight "$(basename "$(echo ../lvgl-2d4*)")"
    bash check-masks

masks.c compares characters 33 through 126 in Montserrat 14 with tight and padded rows on both the default and a copied CPU interface. All 376 buffers, including padding, matched for each build. This does not exercise real GPU memory. No timing data from that host test is used.
