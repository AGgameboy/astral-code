"""Replay paired single-slot swaps with the other four roster positions fixed."""
import analyze

PAIRINGS = (
    ('maruka',13,60,[4,8,12,0]),
    ('ireta',4,61,[13,8,12,0]),
    ('seryuna',12,62,[13,4,8,0]),
    ('emida',0,63,[13,4,8,12]),
    ('nuera',34,64,[13,4,12,0]),
    ('kadomu',13,65,[4,8,12,0]),
)

for label, original, candidate, common in PAIRINGS:
    for suffix, member in (('existing',original),('candidate',candidate)):
        analyze.ARMS[f'{label}-{suffix}']={'party':[member,*common]}
for scenario in ('orba6','zephyra6'):
    mode, number, _ = analyze.STAGES[scenario]
    analyze.STAGES[scenario]=(mode,number,tuple(
        f'{label}-{suffix}' for label, *_ in PAIRINGS for suffix in ('existing','candidate')))

if __name__=='__main__':
    analyze.main()
