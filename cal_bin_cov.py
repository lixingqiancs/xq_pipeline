#!/usr/bin/env python3

import pysam, argparse, pandas as pd, numpy as np

def main(args):
    df_ref_len = pd.read_csv(args.reference_index,sep='\t',header=None, names=['chrom','len','offset','linebases','linewidth'])
    ref_len_dict = dict(zip(df_ref_len['chrom'],df_ref_len['len']))
    chrom_list = ['chr'+str(x) for x in range(1,23)]+['chrX','chrY']
    # chrom_list = df_ref_len['chrom'].tolist()

    with pysam.AlignmentFile(args.infile) as bf, open(args.outfile, 'w') as fout:
        # bin_len = 1000000 # 1M
        for chr_x in chrom_list:
            for i in range((ref_len_dict[chr_x]//args.bin_len)):
                # print(chr_x, i)
                cov_list = bf.count_coverage(chr_x, i*args.bin_len, (i+1)*args.bin_len)
                np_bp = np.array(cov_list)
                cov_bin = np.median([np.sum(np_bp[..., x]) for x in range(np_bp.shape[1])])
                # cov_all.append(cov_bin)
                fout.write(f"{chr_x}\t{i*args.bin_len}\t{(i+1)*args.bin_len}\t{cov_bin}\n")



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="bin coverage")
    parser.add_argument('-i', '--input_file', required=True, type=str, dest='infile', help='<str> Input Bed file.')    
    parser.add_argument('-o', '--out_prefix', required=True, type=str, dest='outfile', help='<str> Prefix of output files.')
    parser.add_argument('-r', '--reference_index', required=False, type=str, default='/mnt/nas1/lixq/database/hg38_full_hla/GRCh38_full_analysis_set_plus_decoy_hla_EBV_HBV.fa.fai', dest='reference_index', help='<str> Reference index file.')
    parser.add_argument('-l', '--bin_length', required=False, type=int, default=1000000, dest='bin_len', help='bin length')
    parser.add_argument('-v', '--version', action='version', version='%(prog)s 1.0')
    args = (parser.parse_args())
    print(args)
    main(args)
