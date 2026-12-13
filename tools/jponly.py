"""Find Japanese retail releases, keeping reviewed editions through future DAT updates."""
import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

from parse import games

HERE = Path(__file__).resolve().parent
# World reissues can contain the original Japanese game, e.g. Yu-Gi-Oh! Early Days.
SKIP = re.compile(
    r'\((Early Days Collection|Virtual Console|Proto|Beta|Demo|Tech Demo|Sample|Unl|Aftermarket|'
    r'Pirate|Kiosk|Program|Test Program|Enhancement Chip|Possible Proto|Alt Proto|Promo|'
    r'DS Expansion Cartridge|Rewritable Cartridge|Hot Mario Campaign)[^)]*\)|\[BIOS\]', re.I)
ENGLISH_REGIONS = {'USA', 'Europe', 'World', 'Australia', 'UK', 'Canada'}


# Reviewed exceptions with no equivalent Retool mapping. A reissue on
# another system only counts if the Japanese content made it across.
EXCLUDED = {
    'gb': {
        'Game Boy Gallery', 'Bomberman GB 2', 'Bitamina Oukoku Monogatari',
        'Ganbare Goemon - Sarawareta Ebisumaru', 'Soreyuke!! Kid', 'Bugs Bunny Collection',
        'Bomberman Collection', 'Selection I & II - Erabareshi Mono & Ankoku no Fuuin',
        'Taito Variety Pack', 'Megami Tensei Gaiden - Last Bible', 'Shanghai Pocket',
    },
    'gba': {
        'Music Recorder MP3', 'Play-Yan', 'Play-Yan Micro',
        'Pocket Monsters Diamond - Pocket Monsters Pearl - Manaphy Present Campaign Senyou Cartridge',
        'Yu-Gi-Oh! Duel Monsters 5 Expert 1 - Taikenban',
        'Double Pack - Sonic Advance & ChuChu Rocket!', 'Double Pack - Sonic Battle & Sonic Advance',
        'Double Pack - Sonic Pinball Party & Sonic Battle',
    },
}


def key(name):
    return re.sub(r'\s*\([^)]*\)', '', name).strip()


def norm(name):
    name = re.sub(r'^(.*), (the|a|an)(\b.*)$', r'\2 \1\3', key(name).lower())
    return re.sub(r'[^a-z0-9]', '', name)


def english_market(row):
    regions = set(re.split(r'\s*[,/]\s*', row.get('region', '')))
    if not regions & ENGLISH_REGIONS:
        return False
    # A language tag is better evidence than the distribution region.
    langs = re.search(r'\(([A-Z][a-z](?:,[A-Z][a-z])*)\)', row['name'])
    if langs:
        return 'En' in langs[1].split(',')
    return not row.get('language') or 'English' in row['language']


def candidates(system, rows, variants, catalog, review=False, previous=None):
    # Never let a GBC alias connect two GB releases (or vice versa).
    parent = {}

    def root(name):
        name = norm(name)
        while name in parent:
            name = parent[name]
        return name

    for group in variants:
        names = [t['searchTerm'] for t in group.get('titles', [])]
        for name in names[1:]:
            first, other = root(names[0]), root(name)
            if first != other:
                parent[other] = first

    listed = {t['game'] for t in catalog['titles'] if t['system'] == system}
    released = {t['game'] for t in catalog.get('released_in_english', []) if t['system'] == system}
    if listed & released:
        raise ValueError(f'{system} in both titles and released_in_english: {sorted(listed & released)}')

    matches = defaultdict(set)
    japanese = defaultdict(list)
    for row in rows:
        name = row['name']
        if SKIP.search(name) or SKIP.search(row.get('rom') or ''):
            continue
        if row.get('region') == 'Japan':
            japanese[key(name)].append(row)
        elif english_market(row):
            matches[root(name)].add(key(name))

    for game, editions in japanese.items():
        aliases = matches[root(game)]
        # Names and Retool families are hints. Existing curated Japanese editions
        # take precedence, including different ports with identical names.
        if game not in listed:
            new_dump = previous is not None and any(r['crc'] not in previous for r in editions)
            if game in released or game in EXCLUDED.get(system, set()):
                if review or new_dump:
                    print(f'{system} reviewed exclusion: {game}')
                continue
            if aliases:
                if review or new_dump:
                    print(f'{system} possible match: {game} -> {", ".join(sorted(aliases))}')
                continue
        langs = sorted({r['language'] for r in editions if r.get('language')})
        names = [r['name'] for r in editions]
        native = any('English' in lang for lang in langs) or any(
            re.search(r'\((?:[A-Z][a-z],)*En[,)]', name) for name in names)
        yield dict(game=game, system=system, crc=sorted({r['crc'] for r in editions}),
                   serial=editions[0].get('serial'), langs=langs, names=names, english=native)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--system', choices=['gb', 'gbc', 'gba'])
    cli.add_argument('--dat', type=Path)
    cli.add_argument('--clones', type=Path)
    cli.add_argument('--titles', type=Path, default=HERE.parent / 'titles.json')
    cli.add_argument('--draft', type=Path, help='write a new catalog draft with candidate additions')
    cli.add_argument('--previous-dat', type=Path, help='flag new Japanese CRCs even with an English match')
    cli.add_argument('--review', action='store_true', help='show all matches even with a previous DAT')
    args = cli.parse_args()
    catalog = json.loads(args.titles.read_text(encoding='utf-8'))
    if args.system or args.dat or args.clones or args.previous_dat or args.draft:
        if not (args.system and args.dat and args.clones):
            cli.error('--system, --dat and --clones go together')
        known = {r['game']: r for r in catalog['titles'] if r['system'] == args.system}
        if not known:
            cli.error('select the matching catalog with --titles')
        variants = json.loads(args.clones.read_text(encoding='utf-8'))['variants']
        previous = None
        if args.previous_dat:
            previous = {r['crc'] for r in games(args.previous_dat) if r.get('region') == 'Japan'}
        for row in candidates(args.system, games(args.dat), variants, catalog, args.review or previous is None, previous):
            old = known.pop(row['game'], None)
            if not old or set(row['crc']) - set(old['crc']):
                print('check revisions:' if old else 'candidate:', json.dumps(row, ensure_ascii=False))
            if old:
                old['crc'].extend(sorted(set(row['crc']) - set(old['crc'])))
            else:
                catalog['titles'].append(dict(game=row['game'], system=args.system, crc=row['crc'],
                                              english='native' if row['english'] else 'none', patches=[]))
        for game in sorted(known):
            print('missing from DAT:', game)
        if args.draft:
            with args.draft.open('x', encoding='utf-8') as out:
                json.dump(catalog, out, ensure_ascii=False, indent=2)
                out.write('\n')
        return

    # Original GB/GBC pipeline for match.py. Never overwrite the maintained list.
    work = HERE / 'work'
    all_games = json.loads((work / 'all.json').read_text(encoding='utf-8'))
    result = []
    for system, suffix in [('gb', ''), ('gbc', '_Color')]:
        path = HERE / 'dl' / f'clone-Nintendo_-_Game_Boy{suffix}_(No-Intro).json'
        variants = json.loads(path.read_text(encoding='utf-8'))['variants']
        result.extend(candidates(system, all_games[system], variants, catalog, args.review))
    (work / 'jponly.json').write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding='utf-8')
    print(len(result), 'candidates')


if __name__ == '__main__':
    main()
