#!/usr/bin/env bash
set -eu
root=$(cd "$(dirname "$0")/../.." && pwd)
jar=${LOGISIM_JAR:-/usr/share/java/logisim-evolution/logisim-evolution.jar}
compiler=${JAVAC:-javac}
runtime=${JAVA:-java}
if ! command -v "$compiler" >/dev/null; then compiler=/usr/lib/jvm/java-21-openjdk/bin/javac; fi
[[ -f "$jar" ]] || { echo "Set LOGISIM_JAR to the Logisim Evolution 4.1.0 JAR" >&2; exit 1; }
version=$("$runtime" -jar "$jar" --version)
[[ "$version" == *"Logisim-evolution v4.1.0"* ]] || { echo "Use Logisim Evolution 4.1.0" >&2; exit 1; }
classes=$(mktemp -d)
trap 'rm -rf "$classes"' EXIT
"$compiler" -cp "$jar" -d "$classes" "$root/tests/arithmetic/LogisimArithmetic.java"
results=${RESULTS:-"$root/.results/multiplication"}
mkdir -p "$results"
for file in "$root"/simulations/multiplication/*/*.circ; do
    name=${file##*/}
    "$runtime" -Xmx512m -Djava.awt.headless=true -cp "$classes:$jar" LogisimArithmetic "M${name:1:1}" "$file" "$results" "$@"
done
