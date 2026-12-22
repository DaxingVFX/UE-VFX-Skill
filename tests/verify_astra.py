"""Check or package the two Chinese Astra 14.2 preview skills and their standalone source."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
from urllib.parse import unquote
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
SKILLS = {
    'unreal-vfx': ('Unreal-VFX-skill', '4.1.0+astra.14.2.review.1'),
    'vfx-concept-to-niagara': ('vfx-concept-to-niagara', '1.6+astra.14.2'),
}
LIST = ROOT / 'tests/astra-files.txt'
GUIDE = ROOT / 'INSTALL.zh-CN.md'
# In the standalone source tree the installation guide becomes the home page.
if not GUIDE.exists():
    GUIDE = ROOT / 'README.md'
SOURCE = 'ue-vfx-skill-astra14.2-zh-source'
SUPPORT = (
    'tests/astra-files.txt',
    'tests/check_material.py',
    'tests/test_astra.py',
    'tests/test_material_depth.py',
    'tests/test_particle_variation.py',
    'tests/test_reference_time.py',
    'tests/test_review_advice.py',
    'tests/test_review_takes.py',
    'tests/test_technique_choice.py',
    'tests/test_texture_channels.py',
    'tests/test_trace_regions.py',
    'tests/test_transfer.py',
    'tests/test_view_evidence.py',
    'tests/test_visual_check.py',
    'tests/test_workflow_gate.py',
    'tests/verify_astra.py',
)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def check_doc(path, boundary):
    text = path.read_text('utf-8-sig')
    for sample in re.findall(r'(?ms)^\x60{3}json\n(.*?)\n\x60{3}[ \t]*$', text):
        json.loads(sample)
    text = re.sub(r'(?ms)^ *\x60{3}.*?^ *\x60{3}[ \t]*$', '', text)
    total = 0
    for link in re.findall(r'!?\[[^\]\n]*\]\(([^)\n]+)\)', text):
        if link.startswith(('https://', 'http://', 'mailto:')):
            continue
        name, _, anchor = unquote(link.strip('<>')).partition('#')
        dest = (path.parent / name).resolve() if name else path
        check(dest.is_relative_to(boundary) and dest.exists(), (path, link))
        if anchor:
            titles = re.findall(r'(?m)^#{1,6} (.+)$', dest.read_text('utf-8-sig'))
            slugs = {re.sub(r'[^\w -]', '', t.lower().strip()).replace(' ', '-') for t in titles}
            check(anchor.casefold() in slugs, (path, link))
        total += 1
    return total


def read_file(path):
    check(path.is_file() and path.resolve() == path and path.is_relative_to(ROOT), path)
    return path.read_bytes()


def safe_entry(name):
    path = PurePosixPath(name)
    check(not path.is_absolute() and path.as_posix() == name and '..' not in path.parts
          and ':' not in name and '\\' not in name and bool(path.parts), name)


def sources():
    docs = [ROOT / 'README.md', ROOT / 'ASTRA-REVIEW.md', ROOT / 'CONTRIBUTORS.md']
    if GUIDE not in docs:
        docs.append(GUIDE)
    check(GUIDE.read_text('utf8').startswith('# Astra 14.2 中文双技能预览版'), GUIDE)
    links, archives, actual = 0, {}, set()
    snapshot = {}
    expected = LIST.read_text('utf8').splitlines()
    check(len(set(n.casefold() for n in expected)) == len(expected), 'Duplicate path')
    for key in expected:
        safe_entry(key)
    for name, (folder, version) in SKILLS.items():
        parent = ROOT / folder
        docs.extend([parent / 'README.md', parent / 'CHANGELOG.md'])
        base = parent / 'skills' / name
        check(base.resolve() == base, base)
        payload = {}
        for path in sorted(base.rglob('*')):
            check(not path.is_symlink() and path.resolve() == path, path)
            if path.is_dir() or '__pycache__' in path.parts or path.suffix == '.pyc':
                continue
            key = path.relative_to(base.parent).as_posix()
            check(key in expected and path.is_file(), key)
            payload[key] = path.read_bytes()
            snapshot[path.relative_to(ROOT).as_posix()] = payload[key]
            actual.add(key)
            if path.suffix == '.md':
                links += check_doc(path, base)
            if path.suffix == '.py':
                compile(payload[key], key, 'exec')
        front = (base / 'SKILL.md').read_text('utf8').split('---\n', 2)
        check(len(front) == 3 and not front[0] and front[2].strip(), name)
        check(f'name: {name}\n' in front[1] and f'  version: "{version}"' in front[1], name)
        check(re.search(r'(?m)^description: \S.+$', front[1]), name)
        ui = (base / 'agents/openai.yaml').read_text('utf8')
        for field in ['display_name', 'short_description', 'default_prompt']:
            value = json.loads(re.search(r'(?m)^  ' + field + r': (".+")$', ui).group(1))
            check(value.strip(), field)
            if field == 'default_prompt':
                check('$' + name in value, field)
            if field == 'short_description':
                check(25 <= len(value) <= 64, field)
        check((base / 'LICENSE-MIT.txt').read_text('utf8') == (ROOT / 'LICENSE').read_text('utf8'),
              name + ' license')
        check(version in (ROOT / 'ASTRA-REVIEW.md').read_text('utf8'), version)
        archives[name + '-astra14.2-preview.zip'] = payload
        for file in ['README.md', 'CHANGELOG.md']:
            snapshot[folder + '/' + file] = read_file(parent / file)
        print(name, version, len(payload), 'files')
    check(actual == set(expected), actual ^ set(expected))
    links += sum(check_doc(p, ROOT) for p in docs)
    print('Local links and anchors:', links)
    # Export only the two skills, their docs, corresponding notices and test files.
    for key in (*SUPPORT, 'LICENSE', 'CONTRIBUTORS.md', 'ASTRA-REVIEW.md'):
        snapshot[key] = read_file(ROOT / key)
    snapshot['README.md'] = read_file(GUIDE)
    # Keep the authors' full declaration. These two links lead outside this subset.
    credits = snapshot['CONTRIBUTORS.md'].decode('utf8')
    for target in ('.github/CODEOWNERS', 'ue-vfx-art-direction/README.md'):
        url = 'https://github.com/DaxingVFX/UE-VFX-Skill/blob/420d6913bad99d08b772b494276abc8ab942ce6c/'
        credits = credits.replace('](' + target + ')', '](' + url + target + ')')
    snapshot['CONTRIBUTORS.md'] = credits.encode('utf8')
    archives[SOURCE + '.zip'] = {SOURCE + '/' + p: data for p, data in snapshot.items()}
    print('Standalone source:', len(snapshot), 'files')
    return archives


def bundles(folder, archives, create):
    dest = folder.resolve()
    guide = dest / 'INSTALL.zh-CN.md'
    for files in archives.values():
        check(len(set(name.casefold() for name in files)) == len(files), 'Duplicate ZIP member')
        for key in files:
            safe_entry(key)
    if create:
        check(not dest.is_relative_to(ROOT), 'Choose a new folder outside the checkout')
        dest.mkdir(parents=True, exist_ok=False)
        guide.write_bytes(read_file(GUIDE))
        for name, files in archives.items():
            with ZipFile(dest / name, 'x') as z:
                for key, data in sorted(files.items()):
                    item = ZipInfo(key, (2026, 12, 22, 0, 0, 0))
                    item.create_system = 3
                    item.external_attr = 0o100644 << 16
                    z.writestr(item, data, compress_type=ZIP_DEFLATED, compresslevel=9)
    manifest = dest / 'SHA256SUMS.txt'
    check(not guide.is_symlink() and guide.read_bytes() == read_file(GUIDE), guide)
    rows = [hashlib.sha256(guide.read_bytes()).hexdigest() + '  ' + guide.name]
    for name, files in sorted(archives.items()):
        path = dest / name
        check(path.is_file() and not path.is_symlink(), name)
        with ZipFile(path) as z:
            check(z.testzip() is None and sorted(z.namelist()) == sorted(files), name)
            for key, data in files.items():
                entry = z.getinfo(key)
                check((entry.external_attr >> 16) & 0o170000 in (0, 0o100000), key)
                check(z.read(key) == data, key)
        rows.append(hashlib.sha256(path.read_bytes()).hexdigest() + '  ' + name)
    if create:
        manifest.write_text('\n'.join(rows) + '\n', encoding='utf8', newline='\n')
    check({p.name for p in dest.iterdir()} == set(archives) | {manifest.name, guide.name}, 'Unexpected file')
    check(not manifest.is_symlink(), manifest)
    check(manifest.read_text('utf8').splitlines() == rows, 'Release checksums')
    print('ZIPs verified:', len(archives), 'SHA-256 digests:', len(rows))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--pack', type=Path)
    mode.add_argument('--check', type=Path)
    args = parser.parse_args()
    found = sources()
    if args.pack or args.check:
        bundles(args.pack or args.check, found, args.pack is not None)
    print('OK')
