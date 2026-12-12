#!/usr/bin/env zsh
#
# Purpose: to run a standalone resolver
#   or to connect to a CDS and control the resolution
#   or to connect to a CDS and view the resolution
#

set -e

export LIBDIR=$( dirname "$0" )/lib

java -Xmx4096m -cp "$LIBDIR/*" org.icpc.tools.resolver.Resolver "$@"
