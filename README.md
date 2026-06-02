# Mapping

In all cases, there are three conditions. So, one sequences in the fasta file exists in six rows in the activity file (three conditions, both orientations).

1. In HepG2: fasta id: `ENSG00000182858`, ids in the activity file: `ENSG00000182858` or `ENSG00000182858_Reversed`.
1. In HepG2: fasta id: `peak11915`, ids in the activity file: `DnasePeakNoPromoter11915` or `DnasePeakNoPromoter11915_Reversed`.
1. In K562: fasta id: `DNasePeakNoPromoter25737`, ids in the activity file: `peak25537` or `peak25537_Reversed`
1. In K562: fasta id: `ENSG00000165949`, ids in the activity file: `ENSG00000165948` or `ENSG00000165948_Reversed`
1. In WTC11: fasta id: `seq25378_F`, ids in the activity file: `seq25378_F`
1. In WTC11: fasta id: `seq25378_R`, ids in the activity file: `seq25378_R`
1. In WTC11: fasta id: `ENSG00000109047_F`, ids in the activity file: `ENSG00000109047_F`
1. In WTC11: fasta id: `ENSG00000109047_R`, ids in the activity file: `ENSG00000109047_R`

# Need to write the processing using these (very weird) mapping
Should be a very simple parsing and merging.

# Merge by aggregates
Each tested sequence has log2 reading from up to three replicates. The following merges them.
```
python aggregate_across_replicates.py -i data/k562_activity_of_sequences.tsv -o data/k562_aggregated.tsv --on-bad-count keep
python aggregate_across_replicates.py -i data/hepg2_activity_of_sequences.tsv -o data/hepg2_aggregated.tsv --on-bad-count keep
python aggregate_across_replicates.py -i data/wtc11_activity_of_sequences.tsv -o data/wtc11_aggregated.tsv --on-bad-count keep
```