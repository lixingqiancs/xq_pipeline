#!/usr/bin/bash

if [ $# -ne 3 ];then
    echo "usage: $0 <.rmdup.srt.bam> <output prefix> <targets BED>"
    exit 1
fi

bam=$1
op=$2 
ref=$3

bin=`dirname $0`

samtools depth $bam | /usr/bin/perl $bin/stat_depth_cov.pl ${ref} ${op} - 

