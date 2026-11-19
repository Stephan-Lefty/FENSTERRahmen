#!/usr/bin/env bash
# Fuehrt einen Befehl in einer Test-VM aus und gibt die Ausgabe zurueck.
#
#     ./in-vm.sh FW-Arch-KDE whoami
#     ./in-vm.sh --als-benutzer FW-Arch-KDE 'echo $XDG_CURRENT_DESKTOP'
#
# Laeuft ueber den qemu-guest-agent, nicht ueber SSH. Grund: Die
# Test-VMs haben keinen SSH-Dienst und sollen auch keinen bekommen -
# ein offener Zugang mit dem Passwort "fenster" ist nichts, das man
# sich ins Netz stellt, auch nicht ins lokale.
#
# ZUM QUOTING: Der Befehl wird base64-kodiert in die VM gebracht und
# dort in eine Datei geschrieben, statt durch drei Shell-Ebenen
# gereicht zu werden (guest-exec -> sh -> su -> sh). Der erste Versuch
# ging genau daran kaputt; ein Befehl mit einem Apostroph darin reicht
# aus. Base64 kennt diese Sorte Problem nicht.

set -euo pipefail

URI="qemu:///system"
BENUTZER="test"
ALS_BENUTZER=0

if [ "${1:-}" = "--als-benutzer" ]; then
    ALS_BENUTZER=1
    shift
fi

VM="${1:?Aufruf: $0 [--als-benutzer] <VM-Name> <Befehl...>}"
shift
[ "${1:-}" = "--" ] && shift
[ $# -gt 0 ] || { echo "Kein Befehl angegeben." >&2; exit 2; }

NUTZLAST=$(printf '%s' "$*" | base64 -w0)

if [ "$ALS_BENUTZER" = "1" ]; then
    # Die Sitzungsumgebung wird aus dem laufenden Shell-Prozess
    # GEHOLT, nicht nachgebaut (gefunden am 19.11.2026 beim ersten
    # Lauf in der Arch-VM):
    #
    # "su - test -c ..." startet eine Anmeldesitzung ohne Bezug zur
    # grafischen. XDG_CURRENT_DESKTOP ist dort leer, und
    # DBUS_SESSION_BUS_ADDRESS zeigt auf nichts. gsettings und
    # kwriteconfig6 laufen dann fehlerfrei durch und schreiben ins
    # Leere - der haeufigste Grund fuer "das Skript lief, geaendert
    # hat sich nichts".
    #
    # /proc/<pid>/environ des Shell-Prozesses hat genau die Variablen
    # einer echten Sitzung. Das ist naeher am Ernstfall als jede
    # nachgebaute Liste.
    HUELLE=$(cat <<SKRIPT
set -e
P=\$(pgrep -u ${BENUTZER} -x plasmashell 2>/dev/null | head -1)
[ -z "\$P" ] && P=\$(pgrep -u ${BENUTZER} -x gnome-shell 2>/dev/null | head -1)
if [ -z "\$P" ]; then
    echo "Keine grafische Sitzung von ${BENUTZER} gefunden." >&2
    exit 3
fi
echo '${NUTZLAST}' | base64 -d > /tmp/fw-befehl.sh
chmod 0755 /tmp/fw-befehl.sh
tr '\0' '\n' < /proc/\$P/environ \
  | grep -E '^(XDG_CURRENT_DESKTOP|XDG_SESSION_DESKTOP|XDG_RUNTIME_DIR|DBUS_SESSION_BUS_ADDRESS|DISPLAY|WAYLAND_DISPLAY|LANG)=' \
  > /tmp/fw-umgebung
chmod 0644 /tmp/fw-umgebung /tmp/fw-befehl.sh
exec setpriv --reuid=${BENUTZER} --regid=${BENUTZER} --init-groups \
    env -i HOME=/home/${BENUTZER} USER=${BENUTZER} \
    PATH=/usr/local/bin:/usr/bin:/bin \
    \$(cat /tmp/fw-umgebung | tr '\n' ' ') \
    /bin/sh /tmp/fw-befehl.sh
SKRIPT
)
else
    HUELLE="echo '${NUTZLAST}' | base64 -d | /bin/sh"
fi

ANFRAGE=$(python3 -c '
import json, sys
print(json.dumps({"execute": "guest-exec", "arguments": {
    "path": "/bin/sh",
    "arg": ["-c", sys.argv[1]],
    "capture-output": True,
}}))' "$HUELLE")

PID=$(virsh -c "$URI" qemu-agent-command "$VM" "$ANFRAGE" \
      | python3 -c 'import json,sys; print(json.load(sys.stdin)["return"]["pid"])')

# Zeitlimit ist Pflicht - ein haengender Befehl in der VM wuerde sonst
# das aufrufende Skript mitnehmen.
for _ in $(seq 1 120); do
    ANTWORT=$(virsh -c "$URI" qemu-agent-command "$VM" \
        "{\"execute\":\"guest-exec-status\",\"arguments\":{\"pid\":${PID}}}")
    if python3 -c 'import json,sys; sys.exit(0 if json.load(sys.stdin)["return"]["exited"] else 1)' \
        <<<"$ANTWORT"; then
        python3 - "$ANTWORT" <<'PY'
import base64, json, sys
antwort = json.loads(sys.argv[1])["return"]
for schluessel in ("out-data", "err-data"):
    roh = antwort.get(schluessel)
    if roh:
        sys.stdout.write(base64.b64decode(roh).decode("utf-8", "replace"))
sys.exit(antwort.get("exitcode", 0))
PY
        exit $?
    fi
    sleep 1
done

echo "Zeitlimit: Der Befehl läuft nach zwei Minuten noch." >&2
exit 1
