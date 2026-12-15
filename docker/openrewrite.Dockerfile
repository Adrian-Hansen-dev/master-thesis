# syntax=docker/dockerfile:1
FROM maven:3.9.9-eclipse-temurin-21

# Standardize locale, timezone, and encoding for reproducible OpenRewrite runs
ENV LANG=C.UTF-8 \
    LC_ALL=C.UTF-8 \
    TZ=UTC \
    MAVEN_OPTS="-Dfile.encoding=UTF-8"

WORKDIR /workspace
