#!/usr/bin/env bash
# Source this from anywhere:  source sim/start_openfoam.sh
# Starts (or reuses) a container with OpenFOAM v2412, pinned by digest (amd64 and arm64), with sim/ mounted at /work.
RWS_SIM="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
RWS_IMAGE="opencfd/openfoam-default@sha256:1ba02114b1c025c370f2e269a07677c16c9bea8d990fcd75ac8378aff9d41b50"
export FOAM_DOCKER="${RWS_CONTAINER:-rws-openfoam}"
export FOAM_ACTIVATE='source $(ls -d /usr/lib/openfoam/openfoam*/etc/bashrc /openfoam/bash.rc 2>/dev/null | head -1)'
if ! docker container inspect "$FOAM_DOCKER" >/dev/null 2>&1; then
  docker run -d --name "$FOAM_DOCKER" -v "$RWS_SIM":/work --entrypoint sleep \
    -e OMPI_ALLOW_RUN_AS_ROOT=1 -e OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1 -e OMP_NUM_THREADS=1 "$RWS_IMAGE" infinity >/dev/null
fi
docker start "$FOAM_DOCKER" >/dev/null
RWS_MOUNT="$(docker inspect -f '{{range .Mounts}}{{if eq .Destination "/work"}}{{.Source}}{{end}}{{end}}' "$FOAM_DOCKER")"
[ "$RWS_MOUNT" = "$RWS_SIM" ] || echo "WARNING: container $FOAM_DOCKER is mounted on $RWS_MOUNT, not this copy. Set RWS_CONTAINER to a new name."
echo "OpenFOAM container: $FOAM_DOCKER"
