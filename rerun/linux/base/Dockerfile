# secretsindex Linux base image (the round-1 recipe): every tool in one image. Network is used at build time only; the benchmark runs with --network none.
# Vaultwarden publishes no release binaries; the official alpine image carries a static one. Only that file is copied.
FROM vaultwarden/server:1.37.5-alpine@sha256:bbe684a02d6b0db54256ff88eac9754f4519284a7b26314afc241fd7d0918191 AS vw
FROM ubuntu:24.04@sha256:562111b88caa79c71391c0c4d3c2114a7d5c35915c20561fd893cb1e07929e6b
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8
RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates curl python3 python3-cryptography git gnupg pass jq unzip xz-utils perl strace tree \
      keepassxc libfuse2t64 file procps \
    && rm -rf /var/lib/apt/lists/*
COPY install/lib.sh /opt/fasb/install/lib.sh
COPY tools.lock.json /opt/fasb/install/tools.lock.json
COPY install/age.sh /opt/fasb/install/
RUN bash /opt/fasb/install/age.sh
COPY install/sops.sh /opt/fasb/install/
RUN bash /opt/fasb/install/sops.sh
COPY install/gopass.sh /opt/fasb/install/
RUN bash /opt/fasb/install/gopass.sh
COPY install/vaults.sh /opt/fasb/install/
RUN bash /opt/fasb/install/vaults.sh
COPY install/rust-tools.sh /opt/fasb/install/
RUN bash /opt/fasb/install/rust-tools.sh
COPY install/js-tools.sh /opt/fasb/install/
RUN bash /opt/fasb/install/js-tools.sh
COPY install/psst.sh /opt/fasb/install/
RUN bash /opt/fasb/install/psst.sh
RUN apt-get update && apt-get install -y --no-install-recommends libopengl0 libegl1 libgl1 libglx0 libxkbcommon0 libxkbcommon-x11-0 libfontconfig1 libdbus-1-3 && rm -rf /var/lib/apt/lists/*
COPY install/keepassxc.sh /opt/fasb/install/
RUN bash /opt/fasb/install/keepassxc.sh
COPY ours /opt/ours
# secretsindex: round 1 also copied a prebuilt secrets-fast 0.1.0 into /opt/ours; round-2 rows use /opt/sf/secrets-fast
# (built from source in ../r2/Dockerfile), so /opt/ours now holds only the bash tool (bin/, VERSION, GIT_COMMIT).
RUN chmod -R a+rX /opt/ours && mkdir -p /bench /out && chown 1000:1000 /bench /out
COPY runner.py /bench/runner.py
ENV PATH=/opt/tools/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin HOME=/bench/home
USER 1000:1000
WORKDIR /bench
RUN mkdir -p /bench/home /bench/stores && python3 -I /bench/runner.py mkfixture /bench/fixture.env
COPY --chown=1000:1000 setup/01-core.sh /bench/setup/
RUN bash /bench/setup/01-core.sh
COPY --chown=1000:1000 setup/02-gopass.sh /bench/setup/
RUN bash /bench/setup/02-gopass.sh
COPY --chown=1000:1000 setup/03-rust.sh /bench/setup/
RUN bash /bench/setup/03-rust.sh
COPY --chown=1000:1000 setup/04-js.sh /bench/setup/
RUN bash /bench/setup/04-js.sh
COPY --chown=1000:1000 setup/05-varlock-keepassxc.sh /bench/setup/
RUN bash /bench/setup/05-varlock-keepassxc.sh
USER root
COPY --from=vw /vaultwarden /opt/tools/bin/vaultwarden
COPY install/extras.sh /opt/fasb/install/
RUN bash /opt/fasb/install/extras.sh
USER 1000:1000
COPY --chown=1000:1000 setup/vw_register.py setup/06-vaultwarden.sh /bench/setup/
RUN bash /bench/setup/06-vaultwarden.sh
COPY --chown=1000:1000 setup/extra-entrypoint.sh /bench/extra-entrypoint.sh
COPY --chown=1000:1000 setup/extra_adapters.py /bench/extra_adapters.py
COPY --chown=1000:1000 gen_adapters.py entrypoint.sh /bench/
ENTRYPOINT ["/bin/bash", "/bench/entrypoint.sh"]
COPY --chown=1000:1000 audit.py /bench/audit.py
