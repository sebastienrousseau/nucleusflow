# syntax=docker/dockerfile:1.7
# Multi-stage minimal container build for NucleusFlow
# SPDX-FileCopyrightText: 2024-2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT

FROM rust:1.100-slim-bookworm@sha256:e7e97f5b70b6b2ddad4aa07a235d2cf56863618ea254483aebf9e93fbac6f3bc AS builder
WORKDIR /app

COPY Cargo.toml Cargo.lock build.rs README.md ./
COPY benches/ ./benches/
COPY src/ ./src/

RUN cargo build --locked --release --bin nucleusflow

FROM gcr.io/distroless/cc-debian12:nonroot@sha256:9dac0a79194e45a7da0158a9c6da57b217585af0786db3845d1f0ec1a0dd182f
WORKDIR /site

COPY --from=builder /app/target/release/nucleusflow /usr/local/bin/nucleusflow

USER nonroot:nonroot
ENTRYPOINT ["nucleusflow"]
CMD ["--help"]
