# audio cue plan for 8 Dec clip, anchored to word times in tl.json (tight voice time). writes audio-cues.json
# gains are on the 4 Dec v19 scale (mix05.py); BED sounds get x1.25, the rest x1.05 inside mix08.py, same as mix05
import json
TL = json.load(open('tl.json'))['lines']
w = lambda i, k: TL[i]['wt'][k]
_a = json.load(open('align.json')); _txt = ''.join(_a['characters']).split('\n')
_ls = []; _c = 0
for _L in _txt: _ls.append(_a['character_start_times_seconds'][_c]); _c += len(_L) + 1
st = lambda i: _ls[i]  # line starts incl. closing (16) and slogan (17)
END = 63.6
C = [
 # S1 window at night (0-3.0): rain bed carries the whole sad opening
 (0.0, 'rainwindow', .20, 1.0, 'S1-S3 rain bed on the window, fades out at 10.2'),
 # S2 desk slump (3.0-7.5)
 (st(1) - 0.05, 'paperslide', .20, 0.96, 'S2 cut to desk, papers'),
 (w(1, 3), 'tick_c', .14, 0.88, 'S2 "แผนพัง" planner page ripped (pencil stroke stand-in)'),
 (w(1, 5) - 0.1, 'phoneglow', .12, 1.0, 'S2 phone lights up, nobody understands'),
 # S3 bed awake, worry clouds (7.5-10.3)
 (st(2) - 0.12, 'whoosh', .17, 0.97, 'transition 1 of 5'),
 (w(2, 4), 'sighwind', .14, 0.92, 'S3 worry clouds swell on "กังวล"'),
 # S4 text card (10.3-14.4)
 (st(3) - 0.08, 'cardslide', .22, 1.0, 'S4 text card slides in'),
 (w(3, 5), 'dotpop', .19, 0.92, 'S4 "พูดง่าย" bubble'),
 (w(3, 7), 'pop', .18, 1.08, 'S4 "แต่ทำยากจริงๆ" highlight lands (after phrase)'),
 # S5 building at night (14.5-18.1)
 (st(4) - 0.1, 'whoosh_b', .17, 1.0, 'transition 2 of 5, pull out to the building'),
 (w(5, 0), 'tick_b', .13, 0.95, 'S5 windows light up one by one (1)'),
 (w(5, 4) - 0.05, 'dotpop', .15, 0.86, 'S5 more windows light (2)'),
 # S6 cloud indoors, hugging knees (18.5-21.2)
 (st(6) - 0.05, 'rain', .18, 0.94, 'S6 small rain from the cloud above her'),
 (w(6, 6), 'puff', .18, 0.82, 'S6 "หนัก" heavy cloud sinks (low puff)'),
 # S7 clouds drift out the window (21.5-24.2)
 (w(7, 3), 'sighwind', .15, 1.08, 'S7 "ผ่านไป" cloud drifts out'),
 (w(7, 9), 'leafrustle', .14, 1.1, 'S7 curtain moves as the last cloud leaves'),
 # S8 research, notebook list (24.5-34.4)
 (st(8) - 0.12, 'whip_c', .28, 1.0, 'transition 3 of 5 into the notebook'),
 (w(8, 1), 'bookopen', .22, 1.0, 'S8 notebook opens'),
 (w(8, 9), 'pencil_b', .20, 1.02, 'S8 "จด" worries written'),
 (w(8, 13), 'pencil_c', .19, 0.97, 'S8 second worry line'),
 (w(9, 2), 'tick_c', .18, 1.04, 'S8 checking back (1)'),
 (w(9, 3) + 0.25, 'tick_b', .15, 0.92, 'S8 checking back (2)'),
 (w(9, 7), 'pop', .24, 1.0, 'S8b big "9 ใน 10" pops in at its real value'),
 (w(9, 14) + 0.25, 'marker', .19, 0.94, 'S8b highlight "ไม่ได้เกิดขึ้นจริง" after the phrase'),
 # S9 jar full of worry clouds (34.8-38.4)
 (st(10) - 0.06, 'cardslide', .19, 0.94, 'S9 jar shot slides in'),
 (w(10, 12), 'dotpop', .17, 1.1, 'S9 small good thing bounces off the full jar'),
 # S10 writing (38.8-45.7)
 (st(11) - 0.1, 'whoosh', .15, 1.04, 'transition 4 of 5 to over-the-shoulder writing'),
 (w(11, 3), 'pencil_long', .20, 1.0, 'S10 writing worries'),
 (w(12, 1), 'pencil_long_b', .20, 1.03, 'S10 writing the good thing'),
 (w(12, 11), 'pencil', .19, 0.96, 'S10 underline "ยังดีอยู่"'),
 # S11 split: dinner / friend message (45.8-49.2)
 (st(13) - 0.05, 'paperslide', .20, 1.06, 'S11 split screen slides in'),
 (w(13, 6), 'phoneglow', .13, 1.04, 'S11 friend message arrives'),
 # S12 asleep (49.5-51.6)
 (w(14, 0), 'bookopen', .20, 0.88, 'S12 notebook closes (book sound pitched down)'),
 (w(14, 3), 'leafrustle', .14, 0.9, 'S12 blanket settles (soft rustle)'),
 # S13 morning match cut (51.9-53.4)
 (st(15) - 0.12, 'whip_d', .26, 1.0, 'transition 5 of 5, match cut night window to morning window'),
 (w(15, 2), 'sighwind', .13, 1.12, 'S13 fresh morning air'),
 # S14 closing card / S15 logo card (Canva from Ice)
 (st(16) - 0.08, 'paperslide', .21, 0.98, 'S14 closing sentence paper card'),
 (st(17) - 0.1, 'notedrop', .30, 1.0, 'S15 logo note card drops'),
]
C.sort()
json.dump({'end': END, 'note': 'time in seconds on the final clip timeline (= tight voice time). gain before the BED x1.25 / other x1.05 multiplier in mix08.py',
           'cues': [{'t': round(t, 3), 'sfx': k, 'gain': g, 'pitch': p, 'why': why} for t, k, g, p, why in C]},
          open('audio-cues.json', 'w'), ensure_ascii=False, indent=1)
# guard: same file never twice in a row
for a, b in zip(C, C[1:]): assert a[1] != b[1], (a, b)
print(len(C), 'cues')
