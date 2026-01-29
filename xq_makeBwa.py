#!/usr/bin/env python3

import argparse, os, pandas as pd


def mkdir(folder_path):
    if not os.path.exists(folder_path):
        os.makedirs(folder_path) 


def main(args):
    df_list = pd.read_csv(args.list, sep=',', header=None, names=['sname','fq1','fq2','rid'])
    rid = 'LCG1002'
    with open(args.outfile,'w') as fout:
        for i, row in df_list.iterrows():
            fout.write('@%s.1.bwa\n' % row['sname'])
            # fout.write('1.bwa\t0\t%s\n' % (f"bwa mem -t 20 {args.ref} {row['fq1']}  {row['fq2']} 2>log/{row['sname']}.stderr.bwa.txt | samtools view -Sb - > {row['sname']}.bam") )
            fout.write('1.bwa\t0\t%s\n' % (f'run-bwamem -o {row['sname']} -t 20 -R "@RG\\tID:{row['sname']}_{rid if rid not in df_list.columns else row['rid']}_L01_germline\\tPL:DNBSEQ\\tSM:{row['sname']}"  -H {args.ref} {row['fq1']} {row['fq2']} | sh ') )
            # fout.write('1.bwa\t0\t%s\n' % (f"ls -lahrt {row['sname']}.bam") )
            fout.write('2.srt\t1\t%s\n' % (f"samtools sort -n -@20 {row['sname']}.aln.bam | samtools fixmate -m -@20 - - | samtools sort -@20  - -o {row['sname']}.srt.bam && rm -f {row['sname']}.bam") )
            if args.rmdup == 1:
                fout.write('3.rmdup\t2\t%s\n' % (f"samtools markdup -r -@20 {row['sname']}.srt.bam {row['sname']}.srt.rmdup.bam") )
                fout.write('4.idx\t3\t%s\n' % (f"samtools index -@20 {row['sname']}.srt.rmdup.bam") )
                fout.write('5.bed\t3\t%s\n' % (f"xq_bam2bed {row['sname']}.srt.rmdup.bam {row['sname']}.bed") )
                fout.write('6.stat1\t3\t%s\n' % (f"samtools flagstat {row['sname']}.srt.bam > {row['sname']}.srt.flagstat") )
                fout.write('7.stat2\t3\t%s\n' % (f"samtools flagstat {row['sname']}.srt.rmdup.bam > {row['sname']}.srt.rmdup.flagstat") )
                fout.write('8.depcov\t3\t%s\n' % (f"depth_coverage_BAM.sh {row['sname']}.srt.rmdup.bam {row['sname']} {args.ref}.fai") )
                fout.write('9.bin\t4\t%s\n' % (f"cal_bin_cov.py -i {row['sname']}.srt.rmdup.bam -o {row['sname']}.1M.cov") )
                fout.write('10.size\t5\t%s\n' % (f"size_histo.pl {row['sname']}.bed > {row['sname']}.srt.rmdup.bed.size") )
                fout.write('11.mapstat\t6,7\t%s\n' % (f"map_stat2.sh {row['sname']}.srt.flagstat {row['sname']}.srt.rmdup.flagstat {row['sname']}") )
            #     # fout.write('12.depcov_sum\t8\t%s\n' % (f"depth_coverage_BAM_summary.sh") )
            #     # fout.write('13.mapstat_sum\t11\t%s\n' % (f"map_stat_summary.sh") )
            # else:
            #     fout.write('3.idx\t2\t%s\n' % (f"samtools index -@20 {row['sname']}.srt.bam") )
            


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Make pipeline for BWA mapping and QC")
    parser.add_argument('-i', '--list', required=True, type=str, dest='list', help='<str> Sample List.')
    parser.add_argument('-f', '--rmdup', required=False, type=int, default=1, dest='rmdup', help='<str> 1: Rmdup.')
    parser.add_argument('-r', '--ref', required=False, type=str, default='/mnt/nas1/lixq/database/hg38-bwakit/hs38DH.fa', dest='ref', help='<str> Reference.')
    parser.add_argument('-o', '--out_prefix', required=False, type=str, default='1.bwa.xqmk', dest='outfile', help='<str> Prefix of output files.')
    parser.add_argument('-v', '--version', action='version', version='%(prog)s 1.0')
    args = (parser.parse_args())
    print(args)
    mkdir('log')
    main(args)
