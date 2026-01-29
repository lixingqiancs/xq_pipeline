#!/bin/bash

{
    echo -e "sample\traw\tmapped\tmap_rate\trmdup\tdup_rate"
    cat *.mapstat | awk '{print $1, $2, $3, $3/$2*100, $4, ($3-$4)/$3*100 }' OFS="\t"
}  > out.stat.map.dup
