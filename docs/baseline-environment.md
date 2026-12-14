# Baseline Execution Environment (`maven:3.8.8-eclipse-temurin-8`)

Spezifikation und vorinstallierten Werkzeuge des Docker-Baseline-Images.

---

## 1. Allgemeine Angaben

| Eigenschaft | Wert |
| :--- | :--- |
| **Docker Base Image** | `maven:3.8.8-eclipse-temurin-8` |
| **Upstream-Quelle** | Offizielles Maven-Image ([`carlossg/docker-maven`](https://github.com/carlossg/docker-maven)) |
| **Basis-Betriebssystem** | Ubuntu LTS (via `eclipse-temurin:8-jdk`) |

---

## 2. Installierte Software & Werkzeuge

### 2.1 Kernkomponenten (Runtime & Build)
* **Java Development Kit (JDK):**
  * Distribution: Eclipse Temurin OpenJDK 8 (Java SE 1.8)
  * Werkzeuge: `java`, `javac`, `jar`, `javadoc` etc.
  * Pfad (`JAVA_HOME`): `/opt/java/openjdk`
* **Build-Tool:**
  * Distribution: Apache Maven `3.8.8`
  * Binärpfad: `/usr/share/maven/bin/mvn` (verlinkt auf `/usr/bin/mvn`)
  * Konfigurationspfad: `/root/.m2`

### 2.2 Versionskontrolle & Remote-Zugriff
* **Git (`git`):**
  * Direkt im Maven-Debian/Ubuntu-Base-Image vorinstalliert.
  * Verwendung im Framework: Klonen der Repositories (`git clone`) und Checkout definierter Commit-Stände (`git checkout <base_commit>`).
* **OpenSSH Client (`openssh-client`):**
  * Bereitstellung von `ssh`, `scp`, `ssh-keygen` für SSH-basierte SCM-Transfers.
* **Transfer & Zertifikate:**
  * `curl`, `wget`
  * `ca-certificates` (System- und Java-Truststore für HTTPS-Abrufe von Abhängigkeiten und Repositories)

### 2.3 Shell & System-Utilities
* **Shells:** GNU Bash (`/bin/bash`), POSIX-kompatible Dash (`/bin/sh`)
* **GNU Coreutils & Textwerkzeuge:**
  * Datei- und Verzeichnisoperationen: `cat`, `ls`, `cp`, `mv`, `rm`, `mkdir`, `chmod`, `find`
  * Textverarbeitung & Parsing: `grep`, `sed`, `awk`, `tail`, `head`, `tr`, `wc`, `xargs` (genutzt in den Automatisierungsskripten z. B. zum Parsen der Datasets)
  * Archivierung: `tar`, `gzip`
  * Prozessverwaltung: `procps` (`ps`, `top`)
* **Paketverwaltung:** `apt` / `apt-get` (erlaubt bei Bedarf reproduzierbare Nachinstallationen)

---

## 3. Standard-Konfigurationen & Umgebungsvariablen

* `JAVA_HOME=/opt/java/openjdk`
* `MAVEN_HOME=/usr/share/maven`
* `MAVEN_CONFIG=/root/.m2`
* `LANG=en_US.UTF-8`
* `MAVEN_OPTS="-Dfile.encoding=UTF-8"` (standardmäßig im Verification-Runner gesetzt)
* `WORKDIR=/workspace`