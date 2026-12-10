SHELL := /usr/bin/env bash

PY_BIN = /usr/bin/env python3
CONFIG_FOLDER = tmp
CONFIG_FILE = ${CONFIG_FOLDER}/config.py

define newpystr
@read -p "$(1) [$(3)]: " thisset ; [[ -z "$$thisset" ]] && echo "$(2) = \"$(3)\"" >> $(4) || echo "$(2) = \"$$thisset\"" >> $(4)
endef

define newpynum
@read -p "$(1) [$(3)]: " thisset ; [[ -z "$$thisset" ]] && echo "$(2) = $(3)" >> $(4) || echo "$(2) = \"$$thisset\"" >> $(4)
endef

define newpystrlist
@echo "$(1)"
@echo -n "$(2) = [" >> $(3)
@while true; do read -p "> " item ; if [ -z "$$item" ]; then break; fi; echo -n "\"$$item\"," ; done | sed 's/,$$//g' >> $(3)
@echo "]" >> $(3)
endef

define appendpystrlist
echo "$(1).append(\"$$(read -p "$(2): " val ; echo $$val)\")" >> $(3)
endef

define getpy
$$(${PY_BIN} <(cat $(2) ; echo "print(str($(1)))"))
endef

define dumpinput
$$(read -p "$(1): " val ; echo "$$val")
endef


all:
	@echo "usage: make <clean | config | addcheck | install >"
	@echo "    NOTE:  addcheck must be run from the Zabbix server"

clean:
	@find -type d | grep '__pycache__' | while read dir; do rm -rfv $$dir; done
	@rm -rfv tmp
	
addcheck:
	@(test -f ${CONFIG_FILE} && echo "contentChecks.append({\"hostname\":\"$(call dumpinput,Enter hostname)\",\"proto\":\"$(call dumpinput,Enter protocol)\",\"uri\":\"$(call dumpinput,Enter URI)\",\"content\":\"$(call dumpinput,Enter content to match)\"})" >> ${CONFIG_FILE}) || echo "Run 'make config' first"

install:
	@${PY_BIN} install.py

config: ${CONFIG_FILE}

${CONFIG_FILE}: ${CONFIG_FOLDER}
	$(call newpystr,Enter Zabbix URL,zabbixUrl,http://127.0.0.1/zabbix,${CONFIG_FILE})
	$(call newpystr,Enter Zabbix username,zabbixUsername,Admin,${CONFIG_FILE})
	$(call newpystr,Enter Zabbix passwrd,zabbixPass,zabbix,${CONFIG_FILE})
	@echo "contentChecks = []" >> ${CONFIG_FILE}


${CONFIG_FOLDER}:
	@[[ ! -d ${CONFIG_FOLDER} ]] && mkdir ${CONFIG_FOLDER}
