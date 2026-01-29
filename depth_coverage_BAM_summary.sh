#!/bin/bash

#cov 
{
echo -e "sample\tcoverage"
for x in *cov.stat; do 
    b=$(basename $x);
    b=${b%.cov.stat}; 
    echo -ne "$b\t" && awk 'END{print  $3}' $x; 
done
} >out.stat.cov

#depth
{
echo -e "sample\tOverall.depth\tAutosome.depth\tEBV.depth\tHBV.HPV.depth"
for x in *dep.stat; do 
    b=$(basename $x); 
    b=${b%.dep.stat}; 
    echo -ne "$b\t" && awk 'NR<=5{d[$1]=$4}END{print d["Overall_depth"], d["Autosome_depth"], d["EBV_depth"], d["HBV_HPV_depth"]}' OFS="\t" $x;
done
} >out.stat.dep
