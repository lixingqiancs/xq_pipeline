use strict;
use warnings;

if(@ARGV!=3)
{
	warn "Usage: <reference.fai> <op> <*.depth>\n";
	exit 1;
}

my $bed=shift;
my $op = shift;

open IN, $bed;
open DEPTH, ">$op\.dep.stat";
open COV, ">$op\.cov.stat";
my %len; #len[ranme]=target length
my $tot_len = 0; #total target length
my $tot_autosome_len = 0; #total target length for rname start with "chr"
my $tot_EBV_len = 0; #total target length for rname start with "chr"
my $tot_HBV_HPV_len = 0; #total target length for rname start with "chr"

#Load target BED file 
while(<IN>)
{
	chomp;
	my @F=split;
	next if $F[0]=~/_random/;
        my $len_tmp = $F[1];
	$len{$F[0]} += $len_tmp;
	$tot_len += $len_tmp;
	if ($F[0]=~/chr\d+/){
            $tot_autosome_len += $len_tmp;
	}elsif ($F[0]=~/chrE|EBV/){
            $tot_EBV_len += $len_tmp;
        }elsif ($F[0]=~/chrH|HBV|HPV/){
            $tot_HBV_HPV_len += $len_tmp;
        }
}
close IN;

#Load depth file from samtools depth 
my %cov; #cov[rname]=number of covered position in rname
my %dep; #dep[5]=number of position with depth >5, keys are 5N 
my $tot_cov = 0; #total number of covered position(number of line in depth file)
my $tot_dep = 0; #sum of depth in all position (sum of column 3 in depth file)
my $tot_autosome_dep = 0; 
my $tot_EBV_dep = 0; 
my $tot_HBV_HPV_dep=0; 


while(<>)
{
	chomp;
	my @F=split;
	$cov{$F[0]}++;
	$tot_cov++;
	$tot_dep+=$F[2];
	if ($F[0]=~/chr\d+/){
	  $tot_autosome_dep+=$F[2];
	}elsif ($F[0]=~/chrE|EBV/){
            $tot_EBV_dep += $F[2];
        }elsif ($F[0]=~/chrH|HBV|HPV/){
            $tot_HBV_HPV_dep += $F[2];
        }

	for(my $i=5; $i<=1000; $i+=5)
	{
	    if($F[2] >= $i)
	    {
		$dep{$i}++;
	    }
	}
}

#Print depth
print DEPTH "#Depth summary", "\n";
print DEPTH join("\t", "Overall_depth", $tot_dep, $tot_len, $tot_dep/$tot_len), "\n";
print DEPTH join("\t", "Autosome_depth", $tot_autosome_dep,$tot_autosome_len, $tot_autosome_dep/$tot_autosome_len), "\n";
print DEPTH join("\t", "EBV_depth",  $tot_EBV_dep, $tot_EBV_len, $tot_EBV_len!=0 ? $tot_EBV_dep/$tot_EBV_len : 0), "\n";
print DEPTH join("\t", "HBV_HPV_depth",  $tot_HBV_HPV_dep, $tot_HBV_HPV_len, $tot_HBV_HPV_len!=0 ? $tot_HBV_HPV_dep/$tot_HBV_HPV_len : 0), "\n";
print DEPTH "\n";

print DEPTH "#Depth, Number of positions with depth greater than a given depth, percentage", "\n";
for my $k (sort {$a<=>$b} keys %dep)
{
	print DEPTH join("\t", $k, $dep{$k}, $dep{$k}/$tot_cov*100), "\n";
}

#Print coverage
for my $ch (keys %len)
{
	$len{$ch}=$len{$ch}||0;
	$cov{$ch}=$cov{$ch}||0;
	my $r=$cov{$ch}/$len{$ch}*100;
	print COV join("\t", $ch, $len{$ch}, $cov{$ch}, $r), "\n";
}

my $r=$tot_cov/$tot_len*100;
print COV "$tot_len\t$tot_cov\t$r\n";

close DEPTH;
close COV;
