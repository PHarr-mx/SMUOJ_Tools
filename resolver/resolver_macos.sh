#!/usr/bin/env zsh
#
# Purpose: to run a standalone resolver
#   or to connect to a CDS and control the resolution
#   or to connect to a CDS and view the resolution
#

set -e

export LIBDIR=$( dirname "$0" )/lib

has_speed=0
has_single_step=0
for arg in "$@"; do
  case "$arg" in
    --speed|--speed=*) has_speed=1 ;;
    --singleStep|--singleStep=*) has_single_step=1 ;;
  esac
done

if [ "$has_speed" -eq 0 ]; then
  set -- "$@" --speed 1.3
fi
if [ "$has_single_step" -eq 0 ]; then
  set -- "$@" --singleStep
fi

java -Xmx4096m -cp "$LIBDIR/*" org.icpc.tools.resolver.Resolver "$@"
