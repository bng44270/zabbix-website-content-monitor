from tmp.config import contentChecks, zabbixUrl, zabbixUsername, zabbixPass
from lib.zabbix import ZabbixConfig
import json
import time

api = ZabbixConfig(zabbixUrl,zabbixUsername,zabbixPass)

api.import_config_from_file("json","content_check_template.json",{"templates":{"createMissing":True,"updateExisting":True},"discoveryRules":{"createMissing":True,"updateExisting":True}})

templateid = api.exists_item("template","templateid","Content Monitor")

hostgroup = api.exists_item("hostgroup","groupid","Content Checks")
if not hostgroup:
  hostgroup = api.create_functional_group("hostgroup","Content Checks")

unique_hosts = list({a["hostname"] for a in contentChecks})

for this_host in unique_hosts:
  hostid = api.exists_host(this_host) 
  if hostid:
    exists = True
    
    use_templates = api.get_host_templates(hostid)
    
    if not templateid in use_templates:
      exists = False
      use_templates.append(templateid)
    
    use_hostgroups = api.get_host_groups(hostid)
    
    if not hostgroup in use_hostgroups:
      exists = False
      use_hostgroups.append(hostgroup)
    
    if not exists:
      hostid = api.update_host(hostid,use_hostgroups,use_templates)
  
  else:
    hostid = api.create_noif_host(this_site,hostgroup,templateid)
  
  macros = json.dumps([{"proto":a['proto'],"uri":a["uri"],"content":a["content"]} for a in contentChecks if a["hostname"] == this_host])
  macroid = api.exists_host_macro(hostid,"{$CONTENT}")
  if macroid:
    api.update_host_macro(macroid,macros)
  else:
    api.add_host_macro(hostid,"{$CONTENT}",macros)

for this_host in unique_hosts:
  hostid = api.exists_host(this_host)
  api.run_discovery_rule(hostid,"Discover Content Checks")
