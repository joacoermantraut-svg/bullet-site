#!/bin/bash
# Publica la web en Netlify sin subir la copia de trabajo del Drive (_drive/).
set -e
cd "$(dirname "$0")/.."
D=$(mktemp -d)
rsync -a --exclude _drive --exclude .git --exclude .netlify --exclude .DS_Store --exclude __pycache__ ./ "$D/"
netlify deploy --prod --dir "$D" --no-build --site d3407972-9a3b-4570-8999-1f5df5682f2e
