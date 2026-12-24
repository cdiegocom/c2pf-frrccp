"""The two expressions that census_result.py uses to name a block and to drop names that plainly are not sizes."""
import re
head=lambda b:' > '.join(re.sub(r'[\{\[\(=\s]*$','',x).strip() for x in b).replace('resource ','r:').replace('variable ','v:').replace('"','')
CUT=re.compile(r'^v:\S*(version|_ver\b|port\b|cidr|timeout|ttl|days|period|account_id|priority|iops|region|cooldown|retention|interval|matcher|protocol(?!\S*cores_num)|image\b)',re.I)
