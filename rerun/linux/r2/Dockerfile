# syntax=docker/dockerfile:1
# secretsindex round-2 layer on top of the base image built from ../base (tag secretsindex-base:local).
# Derived from the Dockerfile that built the published Linux image. Differences, all forced by publishing:
#   - the product source comes from product-src.tar (made by ../fetch_product.sh from the public product repo)
#     instead of a private git archive; the published runs used secrets-fast 0.3.1 built from a private
#     commit, so a rebuild from the public repo will NOT reproduce the recorded secrets_fast_sha256 unless the
#     public repo carries byte-identical source (see GAPS.md)
#   - crates are fetched with `cargo fetch --locked` in a networked step instead of a vendored registry copy;
#     every step that compiles or runs crate code still runs with --network=none
#   - the v0.3 harness is copied to /opt/asb/harness-v03 (the published run copied it there by hand)
# Never built by the secretsindex packager (see GAPS.md).
FROM rust:1.97.1-bookworm@sha256:0e2bcaef56d041a486784e54104a81aebe0da44bd03019bd70bc0401e42e4a97 AS sfbuild
RUN rustup target add x86_64-unknown-linux-musl && rustc --version > /rustc-version.txt && cargo --version >> /rustc-version.txt
COPY product-src.tar /build/src.tar
COPY native /build/native
RUN mkdir -p /build/src /build/out && tar -xf /build/src.tar -C /build/src && rm /build/src.tar
# network: download the locked crates only (no build scripts run here)
RUN cd /build/src/rust/secrets-fast && CARGO_HOME=/cargo-home cargo fetch --locked --target x86_64-unknown-linux-musl \
    && cd /build/native && CARGO_HOME=/cargo-home cargo fetch --locked --target x86_64-unknown-linux-musl
WORKDIR /build/src/rust/secrets-fast
RUN --network=none CARGO_HOME=/cargo-home cargo build --release --locked --offline --target x86_64-unknown-linux-musl \
    && cp target/x86_64-unknown-linux-musl/release/secrets-fast /build/out/secrets-fast
WORKDIR /build/native
RUN --network=none CARGO_HOME=/cargo-home cargo build --release --locked --offline --target x86_64-unknown-linux-musl \
    && cp target/x86_64-unknown-linux-musl/release/sb-spawner target/x86_64-unknown-linux-musl/release/sb-child /build/out/
# Tests, once, as an unprivileged user, recorded (not a gate for the build; read and report the result).
RUN --network=none useradd -m tester && chown -R tester /build /cargo-home && \
    su tester -c 'cd /build/native && CARGO_HOME=/cargo-home cargo test --release --locked --offline --lib' > /build/out/native-test.log 2>&1; \
    echo $? > /build/out/native-test.rc; \
    su tester -c 'cd /build/src/rust/secrets-fast && CARGO_HOME=/cargo-home CARGO_TARGET_DIR=/build/t-test cargo test --release --locked --offline' > /build/out/sf-test.log 2>&1; \
    echo $? > /build/out/sf-test.rc; \
    cp /rustc-version.txt /build/out/; cd /build/out && sha256sum secrets-fast sb-spawner sb-child > SHA256SUMS

FROM secretsindex-base:local
USER root
COPY --from=sfbuild /build/out/secrets-fast /opt/sf/secrets-fast
COPY --from=sfbuild /build/out/sb-spawner /build/out/sb-child /opt/asb/bin/
COPY --from=sfbuild /build/out/SHA256SUMS /build/out/rustc-version.txt /build/out/native-test.log /build/out/native-test.rc /build/out/sf-test.log /build/out/sf-test.rc /opt/asb/build/
COPY harness /opt/asb/harness-v03
RUN chmod 755 /opt/sf /opt/sf/secrets-fast /opt/asb /opt/asb/bin /opt/asb/bin/* && chmod -R go-rwx /opt/asb/harness-v03 /opt/asb/build \
    && chown -R root:root /opt/asb /opt/sf
USER 1000:1000
