#!/bin/sh
# Render the kit as a website and push it to citeyournumbers.org (pair Networks).
set -e
cd "$(dirname "$0")"
quarto render
# slides deliberately not published yet (2026-11-25); to add back:
#   mkdir -p _site/slides && cp ../docs/slides/cite-your-numbers-slides.html _site/slides/
rsync -avz --delete _site/ owasow@owasow.pairserver.com:/usr/www/users/owasow/citeyournumbers.org/
