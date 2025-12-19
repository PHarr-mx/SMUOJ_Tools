#!/usr/bin/env zsh
#
# Purpose: to run a standalone resolver
#   or to connect to a CDS and control the resolution
#   or to connect to a CDS and view the resolution
#

set -e

export LIBDIR=$( dirname "$0" )/lib
UNAME=$( uname  -s )

# macOS specific JVM options for SWT applications
vmoptions=
if [[ "$UNAME" = "Darwin" ]]; then
    vmoptions="-XstartOnFirstThread"
fi

java $vmoptions -Xmx4096m -cp "$LIBDIR/*" org.icpc.tools.resolver.Resolver "$@"
