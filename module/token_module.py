import json
import os
import requests
import time
from datetime import datetime

# 读取 config.json 文件的函数
def load_config(config_path): 
    with open(config_path, 'r') as file:
        return json.load(file)

# 获取 token 的函数
def get_ids4token(config_path):
    config = load_config(config_path) 
    token_url = config["ssotoken"]["url"]
    client_id = config["ssotoken"]["client_id"]
    client_secret = config["ssotoken"]["client_secret"]
    grant_type = config["ssotoken"]["grant_type"]
    scope = config["ssotoken"]["scope"]["api"] 

    # 构建请求数据
    data = {
        'client_id': client_id,
        'client_secret': client_secret,
        'grant_type': grant_type,
        'scope': scope
    }

    response = requests.post(token_url, data=data) 

    if response.status_code == 200:
        token = response.json().get('access_token')
        expries_in = response.json().get('expires_in')
        config["ssotoken"]["token"] = token
        config["ssotoken"]["expires_in"] = time.time() + expries_in
        with open(config_path, 'w') as file:
          json.dump(config, file, indent=4)  # 使用 json.dump 保存为 JSON 格式
        return  token
    else:
        raise Exception("Failed to get token: " + response.text)
    
# 获取有效 token 的函数    
def get_sinotoken(config_path):
    config = load_config(config_path)
    expires_in = config["ssotoken"]["expires_in"]
    token = config["ssotoken"]["token"] 
    
    # 将时间戳转换为 datetime 对象
    # dt_object = datetime.fromtimestamp(expires_in)
    # 格式化为 yyyyMMdd 格式
    # formatted_date = dt_object.strftime('%Y%m%d') 
    
    # 判断 expires_in 和 token 是否有效
    if expires_in !="" and token != "" and  expires_in > time.time() :  
        return token
    else:
        return get_ids4token(config_path)    


# 主程序
def main():
    try: 
        config_path = os.path.join(os.getcwd(), 'arima','config.json') 
        token = get_sinotoken(config_path)  # 获取 token
        print("Access Token:", token)  # 打印获取的 token
    except Exception as e:
        print(e)

if __name__ == "__main__":
    main()