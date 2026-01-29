#!/usr/bin/env python3

import argparse, os, pandas as pd


def mkdir(folder_path):
    if not os.path.exists(folder_path):
        os.makedirs(folder_path) 


def main(args):
    df_list = pd.read_csv(args.list, sep=',', header=None, names=['sname','fq1','fq2'])
    with open(args.outfile,'w') as fout:
        for i, row in df_list.iterrows():
            fout.write('@%s.2.SV\n' % row['sname'])
            fout.write('2.SV\t0\t%s\n' % (f"xq_surveyor3_new 20 {row['sname']}.srt.rmdup.bam SV/{row['sname']} {args.ref} > SV/{row['sname']}.sv.log 2>&1 ") )
            

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Make pipeline for BWA mapping and QC")
    parser.add_argument('-i', '--list', required=True, type=str, dest='list', help='<str> Sample List.')
    parser.add_argument('-r', '--ref', required=False, type=str, default='/mnt/nas1/lixq/database/hg38/GRCh38_no_alt_analysis_set.fasta', dest='ref', help='<str> Reference.')
    parser.add_argument('-o', '--out_prefix', required=False, type=str, default='2.SV.xqmk', dest='outfile', help='<str> Prefix of output files.')
    parser.add_argument('-v', '--version', action='version', version='%(prog)s 1.0')
    args = (parser.parse_args())
    print(args)
    mkdir('SV')
    main(args)