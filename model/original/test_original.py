"""Tests of the original engine's source. Standard library only.

    python3 -m unittest discover -s model/original

The two case half files are not in this repository, so the frame mounts are checked only when ORIGINAL_CASE names the
folder that holds them.
"""
import csv
import math
import os
import pathlib
import re
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / 'tools' / 'interface')]

import check_interface  # noqa: E402
import generate as gen  # noqa: E402

# The crank centre in the axes of the reference table (section 6, "Crank centre")
CRANK = (-211.5, -35.5)
STATUSES = {'measured', 'documented', 'calculated', 'scaled', 'assumed'}


def build(variant, folder):
    """Every generated file of one engine, without the case halves."""
    rows = gen.register(variant)
    d = gen.names(rows)
    gen.write_parts(folder, d, rows)
    (folder / 'main.asm.txt').write_text('\n'.join(gen.assembly(d, gen.TITLES[variant]).lines))
    return d, {p.name: p.read_text() for p in folder.iterdir()}


class Engine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folders = [tempfile.TemporaryDirectory() for _ in range(2)]
        (cls.d, cls.files), (cls.md, cls.modified) = (
            build(v, pathlib.Path(f.name)) for v, f in zip(('unmodified', 'modified'), cls.folders))
        cls.agreed = check_interface.agreed((ROOT / check_interface.REFERENCE).read_text(encoding='utf-8'))

    @classmethod
    def tearDownClass(cls):
        for f in cls.folders:
            f.cleanup()

    def near(self, what, got, x=None):
        """Position against the reference table, within the interface check's limit."""
        across, aft, up, _ = self.agreed[what]
        want = (across, aft - CRANK[0], up - CRANK[1])
        for g, w in zip(got, want):
            if g is not None:
                self.assertAlmostEqual(g, w, delta=check_interface.POSITION, msg=f'{what}: {got} against {want}')

    def test_ports(self):
        """On the scanned 550's deck, the ports stand where the reference table has them."""
        d = self.d
        for c in ('front', 'rear'):
            self.near(f'inlet {c}', gen.world(d, c, (0, -d['in_y'], d['in_z'] + d['drop'])))
            self.near(f'exhaust {c}', gen.world(d, c, (d['ex_x'], d['ex_y'], d['ex_z'] + d['drop'])))

    def test_shafts(self):
        """The scanned SXV's spacer beside the sprocket is 22 mm long and the RXV's is 14 mm."""
        d = self.d
        self.near('output', (d['out_end'] + 22 - 14, d['out_y'], d['out_z']))
        self.near('shifter', (d['sel_end'], d['sel_y'], d['sel_z']))

    @unittest.skipUnless(os.environ.get('ORIGINAL_CASE'), 'ORIGINAL_CASE does not name the folder of the case halves')
    def test_mounts(self):
        folder = pathlib.Path(os.environ['ORIGINAL_CASE'])
        for half in ('left', 'right'):
            text = (folder / f'original_{half}.part.txt').read_text()
            for key, name in (('A', 'pivot_hole'), ('B', 'rear_mount_hole'), ('D', 'upper_mount_bore')):
                y, z = re.search(rf'sketch {name}_plan .*?center: \[([-\d.]+), ([-\d.]+)\]', text).groups()
                self.near(key, (None, float(y), float(z)))

    @unittest.skipUnless(os.environ.get('ORIGINAL_CASE'), 'ORIGINAL_CASE does not name the folder of the case halves')
    def test_gearbox_floor(self):
        """The case half has the floor and the bearing seat where the parts that stand on them are placed."""
        d = self.d
        text = (pathlib.Path(os.environ['ORIGINAL_CASE']) / 'original_left.part.txt').read_text()
        for name, x in (('output_floor', d['box_floor_x']), ('mainshaft_seat', d['main_brg_left_x'] + d['main_brg_left_w'] / 2)):
            self.assertEqual(float(re.search(rf'sketch {name}_plan on yz\(([\d.]+)\)', text).group(1)), x, name)

    @unittest.skipUnless(os.environ.get('ORIGINAL_CASE'), 'ORIGINAL_CASE does not name the folder of the case halves')
    def test_fork_shafts(self):
        """Each fork shaft ends inside a hole in both case halves."""
        d = self.d
        for k in 'ab':
            end = d[f'fork_{k}_end']
            for half, x in (('left', end), ('right', end - d[f'fork_len_{k}'])):
                text = (pathlib.Path(os.environ['ORIGINAL_CASE']) / f'original_{half}.part.txt').read_text()
                top, y, z = map(float, re.search(rf'sketch fork_seat_{k}_plan on yz\((-?[\d.]+)\) \{{ seat = circle\(d: 12, center: \[([-\d.]+), ([-\d.]+)\]', text).groups())
                depth = float(re.search(rf'fork_seat_{k} = cut\(fork_seat_{k}_plan, depth: ([\d.]+)\)', text).group(1))
                self.assertEqual((y, z), (d[f'fork_{k}_y'], d[f'fork_{k}_z']), (k, half))
                self.assertTrue(top - depth + 5 < x <= top if half == 'left' else top - depth < x < top - 5, (k, half))

    def test_register(self):
        for name in ('dimensions.csv', 'modified.csv'):
            with open(HERE / name, newline='') as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len({r['id'] for r in rows}), len(rows))
            for r in rows:
                self.assertIn(r['status'], STATUSES, r['id'])
                self.assertTrue(r['source'] or r['status'] == 'assumed', f"{r['id']} has no source")

    def test_every_dimension_is_used(self):
        text = ''.join((HERE / f).read_text() for f in ('generate.py', 'parts.py'))
        for key in gen.register('unmodified'):
            stems = {key, re.sub(r'^x\d$|^g\d$', '{i}', key), re.sub(r'_[ab]_', '_{k}_', key), re.sub(r'^(front|rear)_', '{c}_', key)}
            self.assertTrue(any(s in text for s in stems), f'{key} is in the register but nothing uses it')

    def test_gear_distances(self):
        """Every meshing pair stands at the distance that its teeth give."""
        d = self.d
        m, crank = d['primary_m'], (0, 0)
        lay, main, out = [(d[f'{k}_y'], d[f'{k}_z']) for k in ('lay', 'main', 'out')]
        self.assertAlmostEqual(math.dist(crank, main), m * (d['pinion_teeth'] + d['clutch_teeth']) / 2, delta=0.4)
        self.assertAlmostEqual(math.dist(crank, lay), m * (d['pinion_teeth'] + d['lay_gear_teeth']) / 2, delta=0.4)
        st, at = d['st'], d['st_at']
        for a, b, r in ((0, 1, (st[0] + st[1]) / 2), (1, 2, st[2] + st[3]), (2, 3, st[3] + st[4])):
            self.assertAlmostEqual(math.dist(at[a], at[b]), r, places=3)
        for _, a, b, module, _, _ in d['pairs']:
            self.assertAlmostEqual(math.dist(main, out), module * (a + b) / 2, places=4)

    def test_camshafts_turn_at_half_speed(self):
        d = self.d
        self.assertEqual(d['pinion_teeth'] * d['lay_teeth'] * 2, d['lay_gear_teeth'] * d['cam_teeth'])

    def test_compression(self):
        """The modified piston's dish gives the ratio that modified.csv asks for."""
        d, m = self.d, self.md
        swept = math.pi / 4 * d['bore'] ** 2 * d['stroke']
        dish = math.pi / 4 * m['dish_d'] ** 2 * m['dish'] * gen.DISH_SHARE
        self.assertAlmostEqual(1 + swept / (swept / (d['ratio'] - 1) + dish), m['ratio'], places=2)
        self.assertEqual(d['dish'], 0)

    def test_only_the_changed_parts_differ(self):
        proposed = {'nup_bearing.part.txt', 'oil_cooler.part.txt'}  # decision D-30
        self.assertEqual(set(self.modified) - set(self.files), proposed)
        self.assertEqual(set(self.files) - set(self.modified), set())
        def drawn(text):
            return [line for line in text.splitlines() if not line.strip().startswith('//')]
        changed = {n for n in self.files if drawn(self.files[n]) != drawn(self.modified[n])}
        self.assertEqual(changed, {'piston.part.txt', 'bucket.part.txt', 'main.asm.txt', 'starter.part.txt',
                                   'starter_double.part.txt', 'starter_idler.part.txt', 'starter_ring.part.txt'})
        a, b = (f['main.asm.txt'].splitlines()[2:] for f in (self.files, self.modified))
        differ = {line for line in set(a) ^ set(b)}
        self.assertTrue(all(any(n in line for n in ('main_bearing_right', 'nup_bearing', 'oil_cooler', 'cooler_place')) for line in differ), differ)

    def test_a_bearing_row_moves_both_sides(self):
        """Changing one camshaft bearing row changes the bearing, its seat in the head and its journal."""
        rows = gen.register('unmodified')
        rows['cam_brg_a'] = {**rows['cam_brg_a'], 'value': '26x44x9'}
        d = gen.names(rows)
        with tempfile.TemporaryDirectory() as folder:
            gen.write_parts(pathlib.Path(folder), d, rows)
            head, cam = ((pathlib.Path(folder) / f'{n}.part.txt').read_text() for n in ('head', 'cam_front'))
        self.assertRegex(head, r'cam_seat_a = .*d: 44\)')
        self.assertIn('seat = circle(d: 26)', cam)
        self.assertRegex('\n'.join(gen.assembly(d, 'x').lines), r'front_cam_bearing_a = part\("bearing.part", bore: 26, outer: 44, width: 9\)')

    def test_changes_tab_follows_the_choices(self):
        """A proposal taken out of modified.csv leaves the Changes tab."""
        listed = lambda d: {n for r in gen.changes_tab(d, self.d)['rows'] for n in r.get('parts', [])}
        self.assertEqual(listed(self.d), set())
        self.assertTrue({'front_piston', 'front_inlet_bucket_a', 'starter_ring', 'main_bearing_right', 'oil_cooler'} <= listed(self.md))


if __name__ == '__main__':
    unittest.main()
