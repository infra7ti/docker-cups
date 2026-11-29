# @file Dockerfile
# @brief Container image definition for Infra7 CUPS (proxy and full variants)
#
# SPDX-FileCopyrightText: 2024-2026 Infra7 Serviços em TI
# SPDX-License-Identifier: GPL-2.0-or-later

FROM debian:stable-slim AS updated-base

ARG VARIANT=${VARIANT:-full}
COPY variants/${VARIANT}/build.env /tmp/
COPY --chmod=0755 scripts/* /sbin/
COPY resources/ /files/

RUN set -eu; \
    apt-get update; \
    apt-get dist-upgrade -y --autoremove; \
    apt-get autoremove -y \
        --purge \
        -o APT::AutoRemove::RecommendsImportant=false; \
    apt-get -y clean; \
    rm -rf /var/lib/apt/lists/*; \
    \
    sed -i -E 's|^([^:]+:[^:]+:[0-9]+:[0-9]+:[^:]*:[^:]*):/bin/(ba)?sh$|\1:/usr/sbin/nologin|' /etc/passwd; \
    passwd -l root


FROM scratch
ARG VARIANT=${VARIANT:-full}
COPY --from=updated-base / /

# Environment variables
ENV TZ="Etc/UTC" \
    HOME=/tmp

LABEL org.opencontainers.image.source="https://github.com/infra7ti/docker-cups" \
      org.opencontainers.image.description="Common Unix Print Server (CUPS)" \
      org.opencontainers.image.author="Infra7 Serviços em TI" \
      org.opencontainers.image.url="https://github.com/infra7ti/docker-cups/blob/main/README.md"\
      org.opencontainers.image.licenses="GPL-2.0-or-later"

# Needed for source shell functions into this Dockerfile
SHELL ["/bin/bash", "-c"]

RUN set -eu; \
    source /tmp/build.env; \
    apt-get update; \
    # install packages \
    echo "${PACKAGES}" | xargs \
        apt-get install -y \
            --no-install-recommends \
            --no-install-suggests; \
    \
    # Override CUPS templates to use modern Web UI \
    __override_templates; \
    # Baked-in config file changes \
    __configure_cups; \
    # Backup cups config in case used does not add their own \
    __backup_cups; \
    # Cleanup build dependencies and temporary files \
    echo "${PURGE_PACKAGES}" | xargs -r \
        apt-get purge -y --auto-remove; \
    apt-get autoremove -y \
        --purge \
        -o APT::AutoRemove::RecommendsImportant=false; \
    apt-get -y clean; \
    rm -rf \
        /files/ \
        /usr/share/doc/* \
        /usr/share/man/* \
        /var/lib/apt/lists/* \
        /var/cache/cups/* \
        /var/spool/cups/* \
        /var/log/* \
        /tmp/*; \
    install -d -o root -g lp -m 1770 /var/spool/cups/tmp


HEALTHCHECK \
    --interval=30s \
    --timeout=5s \
    --start-period=10s \
    --retries=3 \
    CMD ["/sbin/healthcheck"]

EXPOSE 631
EXPOSE 5353/udp

VOLUME [ "/etc/cups" ]

ENTRYPOINT ["/sbin/entrypoint"]
CMD ["/usr/sbin/cupsd","-f"]
