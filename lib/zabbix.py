import requests
from json import load, dumps

class ZabbixConfig:
  def __init__(self,url="http://127.0.0.1",user="Admin",passwd="zabbix"):
    self.API_ENDPOINT = url + "/api_jsonrpc.php"
    self.get_auth_token(user,passwd)
  
  def get_auth_token(self,username,passwd):
    req = {}
    req["jsonrpc"] = "2.0"
    req["method"] = "user.login"
    req["params"] = {}
    req["params"]["username"] = username
    req["params"]["password"] = passwd
    req["id"] = 1

    headers = {}
    headers["Content-Type"] =  "application/json-rpc"

    resp = requests.post(self.API_ENDPOINT, json=req, headers=headers)

    respdata = resp.json()

    if "error" in [a for a in respdata.keys()]:
      if "message" in [a for a in respdata["error"].keys()]:
        print(respdata["error"]["message"])
      if "data" in [a for a in respdata["error"].keys()]:
        print(respdata["error"]["data"])
    else:
      self.TOKEN = respdata["result"]
  
  def import_config_from_file(self,fformat,import_file,rules={}):
    data = ""
    
    with open(import_file,"r") as f:
      data = ''.join(f.readlines())
    
    return self.import_config(fformat,data.strip(),f"File: {import_file}",rules)
      
  def import_config(self,fformat,import_data,details="",rules={}):
    req = {}
    req["jsonrpc"] = "2.0"
    req["method"] = "configuration.import"
    req["params"] = {}
    req["params"]["format"] = fformat
    req["params"]["source"] = import_data
    req["params"]["rules"] = rules
    req["id"] = 1
    
    headers = {}
    headers["Authorization"] = f"Bearer {self.TOKEN}"
    headers["Content-Type"] =  "application/json-rpc"
    
    resp = requests.post(self.API_ENDPOINT, json=req, headers=headers)
    
    respdata = resp.json()
    
    if 'result' in respdata.keys():
      if respdata['result']:
        print(f"Successfully imported {fformat} data ({details})")
    elif 'error' in respdata.keys():
      if 'data' in respdata['error'].keys():
        print(respdata['error']['data'])
      print(dumps(respdata))
  
  def get_host_templates(self,hostid):
    req = {}
    req["jsonrpc"] = "2.0"
    req["method"] = "template.get"
    req["params"] = {}
    req["params"]["output"] = ["templateid"]
    req["params"]["hostids"] = [hostid]
    req["id"] = 1
    
    headers = {}
    headers["Authorization"] = f"Bearer {self.TOKEN}"
    headers["Content-Type"] =  "application/json-rpc"
    
    resp = requests.post(self.API_ENDPOINT, json=req, headers=headers)
    
    respdata = resp.json()
    
    existing_template_ids = []
    
    if "error" in [a for a in respdata.keys()]:
      if "message" in [a for a in respdata["error"].keys()]:
        print(respdata["error"]["message"])
      if "data" in [a for a in respdata["error"].keys()]:
        print(respdata["error"]["data"])
    else:
      if len(respdata["result"]) > 0:
        existing_template_ids = [a['templateid'] for a in respdata["result"]]
        print(f"Found existing templates ({",".join(existing_template_ids)}) for host {hostid}")
    
    return existing_template_ids
  
  def get_host_groups(self,hostid):
    req = {}
    req["jsonrpc"] = "2.0"
    req["method"] = "hostgroup.get"
    req["params"] = {}
    req["params"]["output"] = ["groupid"]
    req["params"]["hostids"] = [hostid]
    req["id"] = 1
    
    headers = {}
    headers["Authorization"] = f"Bearer {self.TOKEN}"
    headers["Content-Type"] =  "application/json-rpc"
    
    resp = requests.post(self.API_ENDPOINT, json=req, headers=headers)
    
    respdata = resp.json()
    
    existing_group_ids = []
    
    if "error" in [a for a in respdata.keys()]:
      if "message" in [a for a in respdata["error"].keys()]:
        print(respdata["error"]["message"])
      if "data" in [a for a in respdata["error"].keys()]:
        print(respdata["error"]["data"])
    else:
      if len(respdata["result"]) > 0:
        existing_group_ids = [a['groupid'] for a in respdata["result"]]
        print(f"Found existing host groups ({",".join(existing_group_ids)}) for host {hostid}")
    
    return existing_group_ids
  
  def exists_host_macro(self,hostid,name):
    req = {}
    req["jsonrpc"] = "2.0"
    req["method"] = "usermacro.get"
    req["params"] = {}
    req["params"]["output"] = "extend"
    req["params"]["hostids"] = [hostid]
    
    req["id"] = 1
    
    headers = {}
    headers["Authorization"] = f"Bearer {self.TOKEN}"
    headers["Content-Type"] =  "application/json-rpc"
    
    resp = requests.post(self.API_ENDPOINT, json=req, headers=headers)
    
    respdata = resp.json()
    
    existing_macro_id = ""
    
    if "error" in [a for a in respdata.keys()]:
      print(dumps(respdata))
    else:
      if len(respdata["result"]) > 0:
        existing_macro_id = respdata["result"][0]["hostmacroid"]
        print(f"Found macro {name} with id {existing_macro_id} on host {hostid}")
    
    return existing_macro_id
  
  def update_host_macro(self,macroid,value):
    req = {}
    req["jsonrpc"] = "2.0"
    req["method"] = "usermacro.update"
    req["params"] = {}
    req["params"]["hostmacroid"] = macroid
    req["params"]["value"] = value
    
    req["id"] = 1
    
    headers = {}
    headers["Authorization"] = f"Bearer {self.TOKEN}"
    headers["Content-Type"] =  "application/json-rpc"
    
    resp = requests.post(self.API_ENDPOINT, json=req, headers=headers)
    
    respdata = resp.json()
    
    update_macro_id = ""
    
    if "error" in [a for a in respdata.keys()]:
      print(dumps(respdata))
    else:
      update_macro_id = respdata["result"]["hostmacroids"][0]
      print(f"Updated macro {update_macro_id}")
    
    return update_macro_id
  
  def add_host_macro(self,hostid,name,value):
    req = {}
    req["jsonrpc"] = "2.0"
    req["method"] = "usermacro.create"
    req["params"] = {}
    req["params"]["hostid"] = hostid
    req["params"]["macro"] = name
    req["params"]["value"] = value
    
    req["id"] = 1
    
    headers = {}
    headers["Authorization"] = f"Bearer {self.TOKEN}"
    headers["Content-Type"] =  "application/json-rpc"
    
    resp = requests.post(self.API_ENDPOINT, json=req, headers=headers)
    
    respdata = resp.json()
    
    new_macro_id = ""
    
    if "error" in [a for a in respdata.keys()]:
      print(dumps(respdata))
    else:
      new_macro_id = respdata["result"]["hostmacroids"][0]
      print(f"Created macro {name} with id {new_macro_id}")
    
    return new_macro_id
  
  def exists_host(self,name,macros=False):
    req = {}
    req["jsonrpc"] = "2.0"
    req["method"] = "host.get"
    req["params"] = {}
    req["params"]["output"] = "extend"
    req["params"]["filter"] = {}
    req["params"]["filter"]["host"] = [name]
    req["id"] = 1
    
    headers = {}
    headers["Authorization"] = f"Bearer {self.TOKEN}"
    headers["Content-Type"] =  "application/json-rpc"
    
    resp = requests.post(self.API_ENDPOINT, json=req, headers=headers)
    
    respdata = resp.json()
    
    existing_host_id = ""
    
    if "error" in [a for a in respdata.keys()]:
      if "message" in [a for a in respdata["error"].keys()]:
        print(respdata["error"]["message"])
      if "data" in [a for a in respdata["error"].keys()]:
        print(respdata["error"]["data"])
    else:
      if len(respdata["result"]) > 0:
        existing_host_id = respdata["result"][0]["hostid"]
        print(f"Found host {name} with id {existing_host_id}")
    
    return existing_host_id
  
  def update_host(self,hostid,groupids=[],templateids=[]):
    req = {}
    req["jsonrpc"] = "2.0"
    req["method"] = "host.update"
    req["params"] = {}
    req["params"]["hostid"] = hostid
    
    if len(groupids) > 0:
      req["params"]["groups"] = [{"groupid":a} for a in groupids]
    
    if len(templateids) > 0:
      req["params"]["templates"] = [{"templateid":a} for a in templateids]
    
    headers = {}
    headers["Authorization"] = f"Bearer {self.TOKEN}"
    headers["Content-Type"] =  "application/json-rpc"
    
    resp = requests.post(self.API_ENDPOINT, json=req, headers=headers)
    
    respdata = resp.json()
    
    updated_host_id = ""
    
    if "error" in [a for a in respdata.keys()]:
      print(dumps(respdata))
    else:
      updated_host_id = respdata["result"]["hostids"][0]
      print(f"Updated {"Templates" if len(templateids) > 0 else ""}{"Host groups" if len(groupids) > 0 else ""} on host {hostid}")
    
    return updated_host_id
  
  def create_noif_host(self,name,groupid="",templateid=""):
    req = {}
    req["jsonrpc"] = "2.0"
    req["method"] = "host.create"
    req["params"] = {}
    req["params"]["host"] = name
    
    if groupid:
      req["params"]["groups"] = []
      req["params"]["groups"].append({"groupid":groupid})
    
    if templateid:
      req["params"]["templates"] = []
      req["params"]["templates"].append({"templateid":templateid})
    
    req["id"] = 1
    
    headers = {}
    headers["Authorization"] = f"Bearer {self.TOKEN}"
    headers["Content-Type"] =  "application/json-rpc"
    
    resp = requests.post(self.API_ENDPOINT, json=req, headers=headers)
    
    respdata = resp.json()
    
    new_host_id = ""
    
    if "error" in [a for a in respdata.keys()]:
      print(dumps(respdata))
    else:
      new_host_id = respdata["result"]["hostids"][0]
      print(f"Created host {name} with id {new_host_id}")
    
    return new_host_id
  
  def create_functional_group(self,type,name):
    req = {}
    req["jsonrpc"] = "2.0"
    req["method"] = f"{type}.create"
    req["params"] = {}
    req["params"]["name"] = name
    req["id"] = 1
    
    headers = {}
    headers["Authorization"] = f"Bearer {self.TOKEN}"
    headers["Content-Type"] =  "application/json-rpc"
    
    resp = requests.post(self.API_ENDPOINT, json=req, headers=headers)
    
    respdata = resp.json()
    
    template_group_id = ""
    
    if "error" in [a for a in respdata.keys()]:
      print(dumps(respdata))
    else:
      template_group_id = respdata["result"]["groupids"][0]
      print(f"Created {type} {name} with id {template_group_id}")
    
    return template_group_id
  
  def exists_item(self,itype,ifield,name,params={}):
    req = {}
    req["jsonrpc"] = "2.0"
    req["method"] = f"{itype}.get"
    req["params"] = {}
    req["params"]["output"] = "extend"
    req["params"]["filter"] = {}
    req["params"]["filter"]["name"] = name
    if params:
      for p in params.keys():
        req["params"][p] = params[p]
    
    req["id"] = 1
    
    headers = {}
    headers["Authorization"] = f"Bearer {self.TOKEN}"
    headers["Content-Type"] =  "application/json-rpc"
    
    resp = requests.post(self.API_ENDPOINT, json=req, headers=headers)
    
    respdata = resp.json()
      
    existing_group_id = ""
    
    if "error" in [a for a in respdata.keys()]:
      print(dumps(respdata))
    else:
      if len(respdata["result"]) > 0:
        existing_group_id = respdata["result"][0][ifield]
        print(f"Found {itype} {name} with id {existing_group_id}")
        
    return existing_group_id
  
  def run_discovery_rule(self,hostid,discovery_rule_name):
    discovery_rule_id = self.exists_item("discoveryrule","itemid",discovery_rule_name,{"hostids":hostid})
    if discovery_rule_id:
      req = {}
      req["jsonrpc"] = "2.0"
      req["method"] = "task.create"
      req["params"] = {}
      req["params"]["type"] = 6
      req["params"]["request"] = {}
      req["params"]["request"]["itemid"] = discovery_rule_id
      req["id"] = 1
      
      headers = {}
      headers["Authorization"] = f"Bearer {self.TOKEN}"
      headers["Content-Type"] =  "application/json-rpc"
      
      resp = requests.post(self.API_ENDPOINT, json=req, headers=headers)
      
      respdata = resp.json()
        
      new_task_id = ""
      
      if "error" in [a for a in respdata.keys()]:
        print(dumps(respdata))
      else:
        if len(respdata["result"]) > 0:
          new_task_id = respdata["result"]["taskids"][0]
          print(f"Discovery rule {discovery_rule_name}({new_task_id}) executed")
    
    else:
      print(f"Discovery rule {discovery_rule_name} not found on host {hostid}")
    
