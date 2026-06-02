import argparse 
import pandas as pd

def main():
    parser = argparse.ArgumentParser(description='Map fasta file to aggregated log2 fold change file')
    parser.add_argument('--fasta', required=True, help='Path to fasta file')
    parser.add_argument('--log2_agg', required=True, help='Path to aggregated log2 fold change file')
    parser.add_argument('--condition', required=True, help='Condition name to use')
    parser.add_argument('--output', required=True, help='Path to output file')
    args = parser.parse_args()

    print(args)

    # Read fasta ids
    fasta_ids = []
    with open(args.fasta, 'r') as f:
        for line in f:
            if line.startswith('>'):
                fasta_ids.append(line[1:].strip())

    # Read log2 fold change file
    log2_df = pd.read_csv(args.log2_agg, sep='\t')
    # name to log2 dict
    name_to_log2 = dict(zip(log2_df['name'], log2_df['log2']))

    # show num of fasta seqs and the num of log2 fold change entries
    print(f'Number of fasta sequences: {len(fasta_ids)}')
    print(f'Number of log2 fold change entries: {len(name_to_log2)}')

    # Map fasta ids to log2 fold change
    if args.condition == 'K562':
        name_ids = []
        for fasta_id in fasta_ids:
            if fasta_id.startswith('UW'):
                # strip UW from beginning and _ from the end
                name_id = fasta_id[2:].split('_')[0]
                name_ids.append(name_id)
            elif fasta_id.startswith('DNasePeakNoPromoter'):
                # remove DNasePeakNoPromoter from beginning
                name_id = fasta_id[len('DNasePeakNoPromoter'):]
                name_ids.append('peak'+name_id)
            else:
                name_ids.append(fasta_id)
        # now check if all name_ids are in name_to_log2
        num_not_found = 0
        for name_id in name_ids:
            if name_id not in name_to_log2:
                num_not_found += 1
        print(f'Number of fasta ids not found in log2 fold change file: {num_not_found}')
        # create output dataframe
        log2_values = []
        for name_id in name_ids:
            if name_id in name_to_log2:
                log2_values.append(name_to_log2[name_id])
            else:                
                log2_values.append('NA')
        output_df = pd.DataFrame({'fasta_id': fasta_ids, 'name_id': name_ids, 'log2': log2_values})
        output_df.to_csv(args.output, sep='\t', index=False)


    elif args.condition == 'HepG2':
        name_ids = []
        for fasta_id in fasta_ids:
            if fasta_id.startswith('UW'):
                # strip UW from beginning and _ from the end
                name_id = fasta_id[2:].split('_')[0]
                name_ids.append(name_id)
            elif fasta_id.startswith('DNasePeakNoPromoter'):
                # remove DNasePeakNoPromoter from beginning
                name_id = fasta_id[len('DNasePeakNoPromoter'):]
                name_ids.append('peak'+name_id)
            else:
                name_ids.append(fasta_id)
        # now check if all name_ids are in name_to_log2
        num_not_found = 0
        for name_id in name_ids:
            if name_id not in name_to_log2:
                num_not_found += 1
        print(f'Number of fasta ids not found in log2 fold change file: {num_not_found}')
        # create output dataframe
        log2_values = []
        for name_id in name_ids:
            if name_id in name_to_log2:
                log2_values.append(name_to_log2[name_id])
            else:                
                log2_values.append('NA')
        output_df = pd.DataFrame({'fasta_id': fasta_ids, 'name_id': name_ids, 'log2': log2_values})
        output_df.to_csv(args.output, sep='\t', index=False)
                


if __name__ == '__main__':    
    main()