# syntax=docker/dockerfile:1
FROM maven:3.8.8-eclipse-temurin-8

# Standardize locale, timezone, and encoding for reproducible baseline builds
ENV LANG=C.UTF-8 \
    LC_ALL=C.UTF-8 \
    TZ=UTC \
    MAVEN_OPTS="-Dfile.encoding=UTF-8"

WORKDIR /workspace
