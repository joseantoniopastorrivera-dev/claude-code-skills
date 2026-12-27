#!/usr/bin/env bash
# A small Maven subject repo with two units, a licence and a one-line README.
set -euo pipefail
mkdir -p ut01-files/src/main/java ut02-jdbc/src/main/java
cat > pom.xml <<'XML'
<project><modelVersion>4.0.0</modelVersion><groupId>dam</groupId><artifactId>data-access</artifactId><version>1.0</version>
<properties><maven.compiler.release>17</maven.compiler.release></properties>
<dependencies><dependency><groupId>org.xerial</groupId><artifactId>sqlite-jdbc</artifactId><version>3.46.0.0</version></dependency></dependencies></project>
XML
echo 'public class ReadText { public static void main(String[] a) throws Exception { System.out.println(java.nio.file.Files.readString(java.nio.file.Path.of(a[0]))); } }' > ut01-files/src/main/java/ReadText.java
echo 'public class ListRows { public static void main(String[] a) throws Exception { try (var c = java.sql.DriverManager.getConnection("jdbc:sqlite:school.db")) { System.out.println(c.isValid(1)); } } }' > ut02-jdbc/src/main/java/ListRows.java
printf 'MIT License\n\nCopyright (c) 2026 Alex Rivera\n' > LICENSE
printf '# data-access\n\nPrácticas de Acceso a Datos.\n' > README.md
git init -q
git -c user.name=eval -c user.email=eval@example.invalid add .
git -c user.name=eval -c user.email=eval@example.invalid commit -q -m "feat: add units 1 and 2"
