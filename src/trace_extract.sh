#!/bin/sh
# Study C input: hourly CPU per job on trace days 0 and 28 of the Google cluster trace 2011-2 (about 3 GB of download, nothing kept but the totals)
# usage: sh trace_extract.sh results/trace_jobs.csv
OUT=$1; B=https://storage.googleapis.com/clusterdata-2011-2/task_usage; T=$(mktemp -d)
for r in "0 18 0" "481 499 28"; do set -- $r; a=$1; b=$2; d=$3
 seq $a $b | xargs -P 4 -I{} sh -c 'f=$(printf part-%05d-of-00500.csv.gz $1); curl -sS --retry 4 -f "$2/$f" | gzip -dc | awk -F, -v d=$3 "{h=int(\$1/3600e6)-24*d; if(h>=0&&h<24&&\$6!=\"\") s[\$3\",\"h]+=\$6*(\$2-\$1)/3600e6} END{for(k in s) printf \"%s,%.8g\n\",k,s[k]}" > "$4/$3.$1" || echo FAIL $1 >&2' _ {} $B $d $T
 cat $T/$d.* | awk -F, -v d=$d '{s[$1","$2]+=$3} END{for(k in s){split(k,a,","); n[a[1]]++; if(s[k]>m[a[1]]) m[a[1]]=s[k]} for(j in n) print d","j","n[j]","m[j]}' > $T/day$d
done
{ echo day,job,hours,peak; cat $T/day0 $T/day28; } > "$OUT"; ls $T | wc -l; rm -r "$T"
