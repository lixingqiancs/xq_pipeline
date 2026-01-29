#!/usr/bin/env python3

import argparse, os, pandas as pd


def mkdir(folder_path):
    if not os.path.exists(folder_path):
        os.makedirs(folder_path) 


def main(args):
    df_list = pd.read_csv(args.list, sep=',', header=None, names=['sname','fq1','fq2'])
    df_AD = pd.read_csv(args.AD, sep=',', header=None, names=['id','seq'])
    with open(args.outfile,'w') as fout:
        for i, row in df_list.iterrows():
            for j, row2 in df_AD.iterrows():
                fout.write('@%s.2.AD.%s\n' % (row['sname'], row2['id']))
                fout.write(f"1.grep1\t0\t zcat {row['fq1']} | grep {row2['seq']} -B1 -A2  > {row['sname']}.{row2['id']}.1.fastq\n")
                fout.write(f"2.grep2\t0\t zcat {row['fq2']} | grep {row2['seq']} -B1 -A2  > {row['sname']}.{row2['id']}.2.fastq\n")
                fout.write(f"3.split\t1,2\t xq_split_reads.py -n {row['sname']} -A {row2['id']} -i {args.list} -S {row2['seq']} \n")
                fout.write(f"4.merge\t3\t cat {row['sname']}.{row2['id']}.A.1.fastq {row['sname']}.{row2['id']}.A.2.fastq > {row['sname']}.{row2['id']}.A.fastq && cat {row['sname']}.{row2['id']}.B.1.fastq {row['sname']}.{row2['id']}.B.2.fastq > {row['sname']}.{row2['id']}.B.fastq && cat {row['sname']}.{row2['id']}.C.1.fastq {row['sname']}.{row2['id']}.C.2.fastq > {row['sname']}.{row2['id']}.C.fastq \n")
                i = 4
                for x in ['A','B','C']:
                    fout.write(f"{i+1}.bwa1_{x}\t4\t bwa aln -t 20 {args.ref} {row['sname']}.{row2['id']}.{x}.fastq > {row['sname']}.{row2['id']}.{x}.sai \n")
                    i += 1
                    fout.write(f"{i+1}.bwa2_{x}\t{i}\t bwa samse {args.ref} {row['sname']}.{row2['id']}.{x}.sai {row['sname']}.{row2['id']}.{x}.fastq > {row['sname']}.{row2['id']}.{x}.sam \n")
                    i += 1
                    fout.write(f"{i+1}.srt_{x}\t{i}\t samtools view -Sb -@10 {row['sname']}.{row2['id']}.{x}.sam | samtools sort -@10 - -o {row['sname']}.{row2['id']}.{x}.srt.bam \n")
                    i += 1
                    fout.write(f"{i+1}.idx_{x}\t{i}\t samtools index -@10 {row['sname']}.{row2['id']}.{x}.srt.bam \n")
                    i += 1
                fout.write(f"{i+1}.table\t{','.join([str(x) for x in range(1, i+1)])}\t xq_genSplitTable.py -n {row['sname']} -A {row2['id']} \n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Make pipeline for BWA mapping and QC")
    parser.add_argument('-i', '--list', required=True, type=str, dest='list', help='<str> Sample List.')
    parser.add_argument('-A', '--AD', required=True, type=str, dest='AD', help='<str> Aadapter List.')
    parser.add_argument('-r', '--ref', required=False, type=str, default='/mnt/nas1/lixq/database/hg38/GRCh38_no_alt_analysis_set.fasta', dest='ref', help='<str> Reference.')
    parser.add_argument('-o', '--out_prefix', required=False, type=str, default='2.AnaFq.xqmk', dest='outfile', help='<str> Prefix of output files.')
    parser.add_argument('-v', '--version', action='version', version='%(prog)s 1.0')
    args = (parser.parse_args())
    print(args)
    main(args)