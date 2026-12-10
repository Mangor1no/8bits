# Headless Godot for Keeper of the Light: import, run, test and export (web, iOS Xcode project).
# Built and run by scripts/godot. The editor window and the final iOS build need the Mac.
FROM debian:bookworm-slim

ARG GODOT_VERSION=4.7.2
ARG TARGETARCH

# xvfb and Mesa's software OpenGL let `scripts/godot shots` render real frames (the Compatibility renderer).
RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates wget unzip libfontconfig1 \
    xvfb xauth libgl1 libglx-mesa0 libgl1-mesa-dri libegl1 libxcursor1 libxinerama1 libxrandr2 libxi6 \
 && rm -rf /var/lib/apt/lists/*

ENV GODOT_URL=https://github.com/godotengine/godot/releases/download/${GODOT_VERSION}-stable

RUN arch=$([ "$TARGETARCH" = "arm64" ] && echo arm64 || echo x86_64) \
 && wget -q "$GODOT_URL/Godot_v${GODOT_VERSION}-stable_linux.${arch}.zip" -O /tmp/godot.zip \
 && unzip -q /tmp/godot.zip -d /tmp/godot \
 && mv /tmp/godot/Godot_v${GODOT_VERSION}-stable_linux.${arch} /usr/local/bin/godot \
 && rm -rf /tmp/godot /tmp/godot.zip

# Only the web and iOS templates are kept (the full set is over a gigabyte unpacked).
RUN wget -q "$GODOT_URL/Godot_v${GODOT_VERSION}-stable_export_templates.tpz" -O /tmp/t.tpz \
 && dest=/root/.local/share/godot/export_templates/${GODOT_VERSION}.stable \
 && mkdir -p "$dest" \
 && unzip -q /tmp/t.tpz 'templates/web*' 'templates/ios*' 'templates/version.txt' -d /tmp/t \
 && mv /tmp/t/templates/* "$dest"/ \
 && rm -rf /tmp/t /tmp/t.tpz

WORKDIR /work/game
ENTRYPOINT ["godot", "--headless"]
