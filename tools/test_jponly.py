import io
import unittest
from contextlib import redirect_stdout

from jponly import candidates


def release(name, region='Japan', crc='11111111', tag=''):
    return dict(name=f'{name} ({region}){tag}', region=region, crc=crc)


def aliases(*names):
    return [{'titles': [{'searchTerm': name} for name in names]}]


class CatalogTest(unittest.TestCase):
    def test_aliases_apply_to_one_system_only(self):
        game = 'Chiki Chiki Machine Mou Race'
        rows = [release(game), release('Wacky Races', 'Europe')]
        catalog = {'titles': []}
        self.assertEqual([g['game'] for g in candidates('gb', rows, [], catalog)], [game])
        self.assertEqual(list(candidates('gbc', rows, aliases(game, 'Wacky Races'), catalog)), [])

    def test_reviewed_edition_keeps_both_revisions_and_only_its_own_crcs(self):
        rows = [release('Mobile'), release('Mobile', 'Japan', '22222222'),
                release('Original'), release('Golf', 'USA'), release('Mobile', 'USA')]
        catalog = {'titles': [dict(system='gba', game='Mobile')]}
        result = list(candidates('gba', rows, aliases('Original', 'Golf', 'Mobile'), catalog))
        self.assertEqual([(g['game'], g['crc']) for g in result], [('Mobile', ['11111111', '22222222'])])
        catalog['released_in_english'] = catalog['titles']
        with self.assertRaises(ValueError):
            list(candidates('gba', rows, [], catalog))

    def test_new_matches_are_reported_and_japanese_reissues_do_not_disqualify_games(self):
        rows = [release('New'), release('New', 'Europe'), release('Old', crc='33333333'),
                release('Old', 'USA'), release('Story'), release('Story', 'World', tag=' (Ja)'),
                release('Story', 'USA', tag=' (Proto)'), release('Story', tag=' (Virtual Console)')]
        output = io.StringIO()
        with redirect_stdout(output):
            found = list(candidates('gba', rows, [], {'titles': []}, previous={'33333333'}))
        self.assertIn('New', output.getvalue())
        self.assertNotIn('Old', output.getvalue())
        self.assertEqual([r['names'] for r in found], [['Story (Japan)']])
