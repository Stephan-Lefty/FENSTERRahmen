#!/usr/bin/env bash
# Kopiert eine Datei in eine Test-VM - auch grosse.
#
#     ./datei-in-vm.sh FW-Debian13-GNOME bild.png /opt/ziel/bild.png
#
# WARUM NICHT in-vm.sh: Dort geht die Nutzlast als Argument durch
# guest-exec, und die Argumentliste hat ein Limit. Bei den
# Hintergrundbildern (rund 2 MB base64) antwortet die VM mit
# "Die Argumentliste ist zu lang" (19.11.2026).
#
# Der Agent kann Dateien stueckweise schreiben (guest-file-open,
# guest-file-write, guest-file-close). Genau das macht dieses Skript,
# in Haeppchen von 192 KB base64.

set -euo pipefail

URI="qemu:///system"
VM="${1:?Aufruf: $0 <VM> <quelle> <ziel>}"
QUELLE="${2:?Quelldatei fehlt}"
ZIEL="${3:?Zielpfad fehlt}"

[ -r "$QUELLE" ] || { echo "Nicht lesbar: $QUELLE" >&2; exit 2; }

agent() {
    virsh -c "$URI" qemu-agent-command "$VM" "$1"
}

# Zum Schreiben oeffnen. "w" legt neu an und kuerzt - gewollt, die
# Datei soll danach genau die Quelle sein und nicht ein Rest davon.
HANDLE=$(agent "$(python3 -c '
import json, sys
print(json.dumps({"execute": "guest-file-open",
                  "arguments": {"path": sys.argv[1], "mode": "wb"}}))' "$ZIEL")" \
    | python3 -c 'import json,sys; print(json.load(sys.stdin)["return"])')

python3 - "$QUELLE" "$HANDLE" <<'PY' | while read -r anfrage; do agent "$anfrage" >/dev/null; done
import base64, json, sys

quelle, handle = sys.argv[1], int(sys.argv[2])
# 24 KB Rohdaten ergeben rund 32 KB base64. Groesser geht nicht:
# virsh bekommt die Anfrage als KOMMANDOZEILENARGUMENT, und schon bei
# 192 KB antwortet es mit "Die Argumentliste ist zu lang"
# (19.11.2026, beim ersten Versuch mit den Hintergrundbildern).
HAPPEN = 24 * 1024

with open(quelle, "rb") as datei:
    while True:
        stueck = datei.read(HAPPEN)
        if not stueck:
            break
        print(json.dumps({
            "execute": "guest-file-write",
            "arguments": {
                "handle": handle,
                "buf-b64": base64.b64encode(stueck).decode("ascii"),
            },
        }))
PY

agent "{\"execute\":\"guest-file-close\",\"arguments\":{\"handle\":${HANDLE}}}" >/dev/null

# Gegenprobe: Groesse am Ziel muss stimmen. Eine halb uebertragene
# Datei ist schlimmer als gar keine - sie sieht vorhanden aus.
ERWARTET=$(stat -c%s "$QUELLE")
TATSAECHLICH=$("$(dirname "${BASH_SOURCE[0]}")/in-vm.sh" "$VM" "stat -c%s '$ZIEL'" | tr -d '[:space:]')
if [ "$ERWARTET" != "$TATSAECHLICH" ]; then
    echo "Übertragung unvollständig: $TATSAECHLICH von $ERWARTET Bytes" >&2
    exit 1
fi
echo "$ZIEL ($ERWARTET Bytes)"
