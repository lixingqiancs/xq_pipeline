#!/usr/bin/bash

if [ $# -ne 3 ];then
    echo "usage: $0 <mapped.bam.flagstat> <rmdup.bam.flagstat> <output prefix>"
    exit 1
fi

mapped=$1
rmdup=$2
op=$3

bin=$(dirname $0)

##Raw reads
#if [ ! -f $fastq ];then 
#    fastq=${fastq}.bz2
#fi 
#lines=$(less $fastq | wc -l | awk '{print $1}')
#raw=$(($lines/4))

#map and dup
{
echo -ne "${op}\t"
cat $mapped | /usr/bin/perl -ane 'print int($1) if /(\S+) +.*read1/'
echo -ne "\t"
cat $mapped | /usr/bin/perl -ane 'print int($1/2) if /(\S+) +.*properly paired/'
echo -ne "\t"
cat $rmdup | /usr/bin/perl -lane 'print int($1/2) if /(\S+) +.*properly paired/'
}>${op}.mapstat
