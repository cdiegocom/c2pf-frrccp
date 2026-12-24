"""PROTOCOL9.md, amendments 1 and 2. The reading of the 585 pairs of enclosing block and attribute, written down as ordered rules after reading the list.
Read by the AI model that assists the author on 2026-12-24. It is not human coding. The first rule that matches decides; what matches none is a size."""
import re
NOT_SIZE=[ # (block, attribute, why)
 (r'.*',r'^(hardlimit|softlimit|height|width|x|y|mode|values|php_pm_.*|debug|windows|quarter|python|scope|field|order|end|start|f_size|number|internal|external|max_players|pal_egg.*|key_bits|renew_.*|account_kind|session_connection_limit|kubernetes|13|costcenter|ois|owner)$','not a quantity of compute, memory or storage'),
 (r'.*',r'^(capacity_rebalance|capacity_type|adjustment_type|ignore_changes|scaling_adjustment|maximum_scaling_step_size|target_value|spot_max_price|cpu_to_scale_up|limit_amount|monthly_spend_limit|burst_limit|maxreceivecount|countnumber|max_pods|port_range|destination_port_range|sftp_uid_start|az_count|aline_az_count|red5pro_cloudstorage.*|node_group_\w+_capacity|default_pods_max|tectonic_azure_\w+_storage_account_type|ec2_on|desiredcapacity|maxsize|minsize|workers)$','policy, limit of use, network, option or application setting'),
 (r'corporate_storage_coalesc|max_poll_records',r'.*','application setting'),
 (r'(private|public)_subnet_range|aws_az_count|cluster_parameters|widgets|validity|timeouts|^output|aws_db_parameter_group|retain_rule|ecs_capacity_provider|aws_ssm_parameter|random_|local_file|oci_core_security_list|kubectl_manifest|aws_eip|aws_route_table|security_group_rule|node_group_(edges|origins|relays|transcoders)$',r'.*','network, identifier, option or number of things that are not machines'),
 (r'module red5pro',r'^node_group_(relays|transcoders|edges|origins)$','on or off'),
 (r'^v:(alarm_|allow|aline_|autoscaling_group|autoscaling_(high|low)_cpu|aws_availability_zone_count|aws_(private|public)_subnet_count|codedeploy|cni_|cpu_(low|high)_threshold|create_|debug_level|deletion_|deployment_m|deregistration|docker_machine_spot|enable|env|family|front_update|generation|height|width|host|http|iam_|istio_helm|key_pair|lans_per_az|nb_users|num_suffix|oauth|os_channel|pipes_firehose|policies|polytomic_tx|project_tags|public_ip|rateLimit|resource_prefix|role_|runners_(machine_max_builds|machine_idle_time|request_concurrency)|s3subscriber|sangrenel_flag|scale_out|sftp|spot_instance_above|ssl|storage-cluster-zones|swarm-cluster-zones|subnet|task_alarm|tuxedo|use_|vault_|wait_|fsx_throughput|images|ansible|arcgis|db_storage_encrypted|storage_type|root_block_type|availability|azs)',r'.*','name of the variable says something else'),
]
UNCLEAR=[
 (r'.*',r'^(on_demand_base_capacity|read_capacity|write_capacity|swap_size|database_scale|compute|drive|k8s_datastores_heap_memory_in_mb|num_of_remote_private_agents.*)$','could be read either way'),
 (r'istio_(egress|ingress) > set',r'^value$','the set does not say which value'),
 (r'^v:(evil_minion_count|runners_limit|max_containers)',r'.*','processes or machines'),
]
def read(block,attr,old,new):
    for v in (old,new):
        if v in ('null','n','') or 'random_id' in v or v.startswith(('azurerm_','aws_','http')): return 'no'
    for b,a,_ in NOT_SIZE:
        if re.search(b,block) and re.search(a,attr): return 'no'
    for b,a,_ in UNCLEAR:
        if re.search(b,block) and re.search(a,attr): return 'unclear'
    # a whole resource switched on or off, by `count` or a map of instance counts
    if {old,new}=={'0','1'} and (attr=='count' or re.search(r'(^|_)instance_counts?( |$)',block)) : return 'no'
    return 'size'
