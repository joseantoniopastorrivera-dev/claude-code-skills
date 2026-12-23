#!/usr/bin/env bash
# A PSP repo whose README has no diagram yet.
set -euo pipefail
mkdir -p ut01-processes/src
echo 'public class Parent { public static void main(String[] a) throws Exception { Process p1 = new ProcessBuilder("java", "Child", "1").start(); Process p2 = new ProcessBuilder("java", "Child", "2").start(); p1.waitFor(); p2.waitFor(); } }' > ut01-processes/src/Parent.java
cat > README.md <<'MD'
# services-and-processes-programming

Processes and threads in Java for the 2nd year of DAM.

## Unit 1: processes

`Parent` launches two `Child` processes with `ProcessBuilder` and waits for both.
MD
git init -q
git -c user.name=eval -c user.email=eval@example.invalid add .
git -c user.name=eval -c user.email=eval@example.invalid commit -q -m "feat(ut01): add parent and child processes"
