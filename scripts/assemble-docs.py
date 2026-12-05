"""Assemble a GitHub Pages documentation tree from a snapshot and sealed release ZIPs."""

import argparse
import hashlib
import html
import json
import re
import shutil
import stat
import zipfile
from pathlib import Path, PurePosixPath
from urllib.parse import quote
from xml.etree import ElementTree


BASE = 'https://today-infra.cn/docs/'
ICP_RECORD = '蜀ICP备17031147号-5'
VERSION = r'\d+\.\d+(?:\.\d+)?(?:-(?:Draft|Alpha|Beta|RC)\.\d+)?'
LIMIT = 1_000_000_000  # GitHub Pages published site size limit
FILES = ('reference/index.html', 'reference/_/css/site.css', 'reference/sitemap.xml',
         'api/index.html', 'api/element-list', 'api/allclasses-index.html')
BUILD_TIME = re.compile(r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} UTC')


def archive_manifest(path):
  manifest = json.loads(path.read_text())
  versions = {}
  for release in manifest['versions']:
    version = release['version']
    if not re.fullmatch(VERSION, version) or version in versions:
      raise ValueError(f'Invalid or duplicate release: {version}')
    for key, length in (('commit', 40), ('sha256', 64)):
      if not re.fullmatch(rf'[0-9a-f]{{{length}}}', release[key]):
        raise ValueError(f'Invalid {key} for {version}')
    versions[version] = release
  if manifest['latest'] is not None and manifest['latest'] not in versions:
    raise ValueError('latest must name an archived version')
  return manifest['latest'], versions


def verify(directory, path, version, commit, require_build_time=False):
  for filename in FILES:
    file = directory / filename
    if not file.is_file() or file.stat().st_size == 0:
      raise ValueError(f'Missing or empty artifact: {file}')
  if (directory / 'version.txt').read_text().strip() != version:
    raise ValueError(f'Artifact version mismatch: {path}')
  if (directory / 'commit.txt').read_text().strip() != commit:
    raise ValueError(f'Artifact commit mismatch: {path}')
  build_time_file = directory / 'build-time.txt'
  if build_time_file.is_file():
    if not BUILD_TIME.fullmatch(build_time_file.read_text().strip()):
      raise ValueError(f'Invalid build time: {path}')
  elif require_build_time:
    raise ValueError(f'Missing build time: {path}')
  sitemap = (directory / 'reference/sitemap.xml').read_text()
  if f'<loc>{BASE}{path}/reference/' not in sitemap:
    raise ValueError(f'Incorrect Antora base URL: {path}')


def unpack(archive, destination, checksum):
  digest = hashlib.sha256()
  with archive.open('rb') as stream:
    for chunk in iter(lambda: stream.read(1024 * 1024), b''):
      digest.update(chunk)
  if digest.hexdigest() != checksum:
    raise ValueError(f'Archive checksum mismatch: {archive.name}')
  with zipfile.ZipFile(archive) as bundle:
    paths = set()
    for entry in bundle.infolist():
      path = PurePosixPath(entry.filename)
      if (path.is_absolute() or '..' in path.parts or str(path) == '.' or path in paths
          or '\\' in entry.filename or stat.S_ISLNK(entry.external_attr >> 16)):
        raise ValueError(f'Unsafe or duplicate archive path: {entry.filename}')
      paths.add(path)
    if sum(entry.file_size for entry in bundle.infolist()) > LIMIT:
      raise ValueError(f'Archive exceeds Pages size limit: {archive.name}')
    bundle.extractall(destination)


def redirect(source, target):
  if source.exists():
    raise ValueError(f'Redirect would replace a document: {source}')
  source.parent.mkdir(parents=True, exist_ok=True)
  target = html.escape(target, quote=True)
  source.write_text(f'''<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><title>文档地址已更新</title>
<link rel="canonical" href="{target}">
<meta http-equiv="refresh" content="0; url={target}">
<p><a href="{target}">打开文档</a></p>
<script>location.replace(document.querySelector('a').href + location.search + location.hash)</script>
</html>
''', encoding='utf-8')


def link_entries(path, version):
  channel = version.partition('-')[2].split('.')[0].lower() or 'release'
  return {'version': version, 'channel': 'snapshot' if path == 'snapshot' else channel, 'path': path,
          'reference': f'{path}/reference/', 'api': f'{path}/api/'}


def version_row(entry):
  name = html.escape(entry['version'])
  reference, api = entry['reference'], entry['api']
  return (f'<li><strong>{name}</strong> <a href="{reference}">参考手册</a> '
          f'<a href="{api}">Java API</a></li>')


def assemble(site, snapshot, manifest_path, archives, template, icp_record=ICP_RECORD):
  latest, releases = archive_manifest(manifest_path)
  docs = site / 'docs'
  docs.mkdir()
  current = (snapshot / 'version.txt').read_text().strip()
  commit = (snapshot / 'commit.txt').read_text().strip()
  if not re.fullmatch(VERSION + '-SNAPSHOT', current) or not re.fullmatch('[0-9a-f]{40}', commit):
    raise ValueError('Invalid snapshot identity')
  verify(snapshot, 'snapshot', current, commit, require_build_time=True)
  build_time = (snapshot / 'build-time.txt').read_text().strip()
  shutil.copytree(snapshot, docs / 'snapshot')
  redirect(docs / 'snapshot/index.html', BASE + 'snapshot/reference/')
  versions = []
  for version, release in releases.items():
    target = docs / version
    unpack(archives / f'{version}.zip', target, release['sha256'])
    verify(target, version, version, release['commit'])
    redirect(target / 'index.html', BASE + f'{version}/reference/')
    versions.append(link_entries(version, version))

  if latest:
    redirect(docs / 'latest/index.html', BASE + f'{latest}/reference/')
    for section in ('reference', 'api'):
      redirect(docs / f'latest/{section}/index.html', BASE + f'{latest}/{section}/')
  snapshot_entry = link_entries('snapshot', current)
  index = {'project': 'today-infrastructure', 'latest': latest, 'snapshot': current,
           'versions': [snapshot_entry, *versions]}
  (docs / 'versions.json').write_text(json.dumps(index, indent=2) + '\n')
  rows = '\n'.join(map(version_row, versions)) or '<li>暂无已归档版本。</li>'
  recommendation = (f'<a href="latest/">{html.escape(latest)}</a>' if latest
                    else '尚未指定推荐版本。')
  record = html.escape(icp_record.strip())
  record_markup = (
    f'<p class="site-record"><a href="https://beian.miit.gov.cn/">{record}</a></p>' if record else '')
  homepage = site / 'index.html'
  if homepage.is_file():
    home_html = (homepage.read_text(encoding='utf-8')
                 .replace('<!-- build-time -->', f'文档构建时间：{html.escape(build_time)}')
                 .replace('<!-- icp-record -->', record_markup))
    homepage.write_text(home_html, encoding='utf-8')
  docs_html = (template.read_text(encoding='utf-8')
               .replace('<!-- snapshot -->', version_row(snapshot_entry))
               .replace('<!-- latest -->', recommendation).replace('<!-- releases -->', rows)
               .replace('<!-- build-time -->', f'文档构建时间：{html.escape(build_time)}')
               .replace('<!-- icp-record -->', f'<footer>{record_markup}</footer>' if record_markup else ''))
  (docs / 'index.html').write_text(docs_html, encoding='utf-8')

  # Preserve bookmarks from the original, unversioned Antora deployment.
  for source in (snapshot / 'reference').rglob('*.html'):
    relative = source.relative_to(snapshot / 'reference')
    if relative.as_posix() not in ('index.html', '404.html'):
      redirect(docs / relative, BASE + 'snapshot/reference/' + quote(relative.as_posix()))

  namespace = 'http://www.sitemaps.org/schemas/sitemap/0.9'
  ElementTree.register_namespace('', namespace)
  sitemap = ElementTree.Element(f'{{{namespace}}}sitemapindex')
  for path in ['snapshot', *releases]:
    node = ElementTree.SubElement(sitemap, f'{{{namespace}}}sitemap')
    ElementTree.SubElement(node, f'{{{namespace}}}loc').text = BASE + f'{path}/reference/sitemap.xml'
  ElementTree.ElementTree(sitemap).write(docs / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
  if sum(file.stat().st_size for file in site.rglob('*') if file.is_file()) > LIMIT:
    raise ValueError('Combined site exceeds the GitHub Pages size limit')


if __name__ == '__main__':
  parser = argparse.ArgumentParser(description=__doc__)
  for option in ('site', 'snapshot', 'archives', 'template'):
    parser.add_argument(f'--{option}', required=True, type=Path)
  parser.add_argument('--manifest', dest='manifest_path', required=True, type=Path)
  parser.add_argument('--icp-record', default=ICP_RECORD, help='ICP filing number shown in the site footer')
  assemble(**vars(parser.parse_args()))
