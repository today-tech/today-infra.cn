#!/usr/bin/env bash
set -euo pipefail

framework=$(cd "$1" && pwd)
destination=$(python3 -c 'import sys; from pathlib import Path; print(Path(sys.argv[1]).resolve())' "$2")
channel=$3
scripts=$(cd "$(dirname "$0")" && pwd)
version=$(awk -F= '$1 == "version" { print $2 }' "$framework/gradle.properties")

if [[ $channel == snapshot ]]; then
  [[ $version == *-SNAPSHOT ]] || { echo 'Expected a SNAPSHOT version on master' >&2; exit 1; }
else
  [[ $channel == "$version" && $version != *-SNAPSHOT ]] || exit 1
  tag=$(git -C "$framework" rev-parse --verify "refs/tags/v$version^{commit}")
  [[ $tag == "$(git -C "$framework" rev-parse HEAD)" ]] || { echo "Expected v$version checkout" >&2; exit 1; }
fi

cd "$framework"
export URL="https://today-infra.cn/docs/$channel/reference"
playbook=infra-docs/antora-playbook-pages.yml
[[ ! -e $playbook && ! -e $destination ]] || exit 1
supplemental=$(mktemp -d)
trap 'rm -f "$playbook" "$supplemental/img/project-icon.svg" "$supplemental/img/logo.svg" "$supplemental/partials/head-icons.hbs"; rmdir "$supplemental/img" "$supplemental/partials" "$supplemental"' EXIT
mkdir -p "$supplemental/img" "$supplemental/partials"
cp .idea/icon.svg "$supplemental/img/project-icon.svg"
# Replace the theme's header logo without overriding its layout or dark-mode styling.
cp .idea/icon.svg "$supplemental/img/logo.svg"
printf '%s\n' '<link rel="icon" href="{{{uiRootPath}}}/img/project-icon.svg" type="image/svg+xml">' > "$supplemental/partials/head-icons.hbs"
sed -e 's/redirect_facility: httpd/redirect_facility: static/' \
    -e "s|primary-site-url: .*|primary-site-url: $URL|" \
    -e "/^ui:/a\\
  supplemental_files: '$supplemental'
" \
    -e "/^  attributes:/a\\
    today-framework-api: https://today-infra.cn/docs/$channel/api/infra\\
    api-documentation: https://today-infra.cn/docs/$channel/api\\
    today-framework-docs-root: https://today-infra.cn/docs\\
    today-framework-reference: $URL
" infra-docs/antora-playbook.yml > "$playbook"

gradle=(./gradlew -DCI=true --no-daemon --no-configuration-cache --max-workers=4)
"${gradle[@]}" :infra-docs:antora --playbook "${playbook#infra-docs/}"
"${gradle[@]}" --init-script "$scripts/archive-javadoc.gradle" :infra-docs:api --rerun

reference=infra-docs/build/site
api=infra-docs/build/docs/javadoc
test -s "$reference/index.html"
test -s "$reference/_/css/site.css"
cmp .idea/icon.svg "$reference/_/img/project-icon.svg"
cmp .idea/icon.svg "$reference/_/img/logo.svg"
grep -Fq "<loc>$URL/" "$reference/sitemap.xml"
test -s "$api/index.html"
test -s "$api/element-list"
test -s "$api/allclasses-index.html"

# Serve changed styles under a new URL while retaining site.css for cached HTML.
python3 - "$reference" <<'PY'
import hashlib
import re
import sys
from pathlib import Path

reference = Path(sys.argv[1])
stylesheet = reference / '_/css/site.css'
content = stylesheet.read_bytes()
fingerprint = hashlib.sha256(content).hexdigest()[:16]
filename = f'site.{fingerprint}.css'
stylesheet.with_name(filename).write_bytes(content)

link = re.compile(r'(<link rel="stylesheet" href="[^"<>]*/_/css/)site\.css(")')
for page in reference.rglob('*.html'):
  source = page.read_text(encoding='utf-8')
  updated = link.sub(lambda match: f'{match[1]}{filename}{match[2]}', source, count=1)
  if page == reference / 'index.html' and updated == source:
    raise SystemExit('Antora home page is missing the expected stylesheet link')
  if updated != source:
    page.write_text(updated, encoding='utf-8')
PY

mkdir -p "$destination"
cp -a "$reference" "$destination/reference"
cp -a "$api" "$destination/api"
printf '%s\n' "$version" > "$destination/version.txt"
git rev-parse HEAD > "$destination/commit.txt"
date -u '+%Y-%m-%d %H:%M:%S UTC' > "$destination/build-time.txt"
