FROM debian:trixie-slim

ARG BUILD_DATE=unknown
ARG VERSION=unknown
ARG USER=hivemind
ARG ALPHA=true

ENV DEBIAN_FRONTEND noninteractive

SHELL ["/bin/bash", "-c"]

RUN apt-get update \
  && apt-get install -y --no-install-recommends git curl python3-dev python3-pip python3-venv vim python3-wheel g++ vlc build-essential libatomic1 alsa-utils libasound2-plugins flac libportaudio2 pulseaudio-utils pipewire pipewire-alsa mpg123 music123 sox swig\
  && c_rehash \
  && useradd --no-log-init $USER -m -c "HiveMind user" \
  && python3 -m venv /home/${USER}/.venv \
  && . /home/${USER}/.venv/bin/activate \
  && mkdir -p /home/${USER}/{.config,.cache,.local/share}/mycroft \
  && chown ${USER}:${USER} -R /home/${USER} \
  && apt-get --purge autoremove -y \
  && apt-get clean \
  && rm -rf ${HOME}/.cache /var/lib/apt /var/log/{apt,dpkg.log}

USER $USER

ENV IS_OVOS_CONTAINER "true"
ENV PATH /home/${USER}/.venv/bin:$PATH
ENV VIRTUAL_ENV /home/${USER}/.venv

COPY mycroft.conf.example /etc/mycroft/mycroft.conf
COPY --chown=${USER}:${USER} server.json.example /home/${USER}/.config/hivemind-core/server.json
COPY --chown=${USER}:${USER} ./docker_entrypoint.sh /usr/local/bin/entrypoint.sh
COPY --chown=${USER}:${USER} . /tmp/hivemind-player-protocol

RUN chmod +x /usr/local/bin/entrypoint.sh

# Docker makes a missing parent folder of a mount as root, and the player must
# write its log to ~/.local/state/mycroft.
# pip takes a prerelease only when a requirement names one, so each HiveMind
# package needs a prerelease floor here.
RUN pip3 --no-cache-dir install "/tmp/hivemind-player-protocol[extras]" \
    "hivemind-core>=5.4.23a1" "hivemind-redis-database>=0.2.0a1" "hivemind-http-protocol>=0.0.25a2" ahocorasick-ner \
  && mkdir -p ${HOME}/.config/{hivemind/hivemind-core,hivemind-core} ${HOME}/.local/{hivemind,share/hivemind,state/hivemind,state/mycroft}

ENTRYPOINT ["/bin/bash", "/usr/local/bin/entrypoint.sh"]

WORKDIR /home/${USER}
