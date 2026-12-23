def get_configs(lua_script_master):
    configCount = 0
    status = {}
    configs = {}
    with open(lua_script_master, 'r') as content:
        lines = content.readlines()

    for line in lines:
        if 'local config' in line:
            configCount += 1
            configs[configCount] = line.strip().split(" ", -1)[1]
            status[configCount] = line.strip().split(" = ", -1)[1]

    configCount += 1

    return configs, status, configCount

def replace_values(lua_script_master, lua_script_public):
    
    parsing = True
    configs, status, configCount = get_configs(lua_script_master)

    with open(lua_script_master, 'r') as content:
        lines = content.readlines()      

    for line_no, line in enumerate(lines):
        j = 1
        while j < (configCount):
            if status[j] == "true":
                j += 1
                continue
            else:
                if parsing:
                    if f"--Start {configs[j]}" in line:
                        parsing = False
                        lines[line_no] = lines[line_no].replace(line, "")
                        break
                else:
                    if f"--End {configs[j]}" in line:
                        parsing = True
                        j = 1
                        lines[line_no] = lines[line_no].replace(line, "")
                        break
                    else:
                        lines[line_no] = lines[line_no].replace(line, "")
                        break
                break
        
        line_no += 1


    with open(lua_script_public, 'w') as content:
        content.seek(0)
        content.truncate()
        content.writelines(lines)


if __name__ == '__main__':
    replace_values("master_lua_script.lua", "public_lua_script.lua")