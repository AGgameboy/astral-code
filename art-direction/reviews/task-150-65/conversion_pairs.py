"""Compare each new converter with the existing ★3 converter in the same slot."""
import analyze

pairs = {'finn':[8,13,4,12,0], 'ireta':[61,13,4,12,0], 'nuera':[64,13,4,12,0]}
for label, party in pairs.items():
    analyze.ARMS[label] = {'party':party}
for scenario in ('orba6','zephyra6'):
    mode, number, _ = analyze.STAGES[scenario]
    analyze.STAGES[scenario] = (mode,number,tuple(pairs))

if __name__=='__main__':
    analyze.main()
