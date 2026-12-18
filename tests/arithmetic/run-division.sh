#!/usr/bin/env bash
set -eu
root=$(cd "$(dirname "$0")/../.." && pwd)
jar=${LOGISIM_JAR:-/usr/share/java/logisim-evolution/logisim-evolution.jar}
compiler=${JAVAC:-javac}
if ! command -v "$compiler" >/dev/null; then compiler=/usr/lib/jvm/java-21-openjdk/bin/javac; fi
classes=$(mktemp -d)
trap 'rm -rf "$classes"' EXIT
"$compiler" -cp "$jar" -d "$classes" "$root/tests/arithmetic/LogisimArithmetic.java"
results=${RESULTS:-"$root/docs/division/results"}
mkdir -p "$results"
for file in "$root"/simulations/division/*/*.circ; do
    name=${file##*/}
    java -Xmx512m -Djava.awt.headless=true -cp "$classes:$jar" LogisimArithmetic "D${name:1:1}" "$file" "$results" "$@"
done
