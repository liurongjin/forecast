from urllib.parse import urljoin
from token_module import get_sinotoken 
from urllib.parse import urlencode
import os 
import requests 
import json

def request_dsacapi(url, data, method='POST'): 
    #定义默认的url
    basc_url = "http://dascapi.sinok8s.cn"
    if url.startswith("http:") ==False:
        url = urljoin(basc_url, url)     
    try:
        # 获取 token
        config_path = os.path.join(os.getcwd(), 'arima','config.json') 
        token = get_sinotoken(config_path)
        headers = {'Authorization': f'Bearer {token}','Content-Type': 'application/json'}   

        if method == 'GET':
            # 构造查询字符串
            query_string = urlencode(data)
            full_url = f"{url}?{query_string}"
            response = requests.get(full_url, headers=headers)
        else:
            response = requests.post(url, headers=headers, data=json.dumps(data))
           
         # 检查响应状态
        response.raise_for_status()  # 抛出异常以便捕获非 200 状态码

        # 返回成功的 JSON 数据
        return response.json()  

    except requests.HTTPError as http_err:
        # 处理 HTTP 错误
        return {
            "IsSuccess": False,
            "Message": f"HTTP error occurred: {http_err}",
            "StatusCode": response.status_code,
            "ResponseText": response.text
        }
    except Exception as e:
        # 处理其他错误
        return {
            "IsSuccess": False,
            "Message": f"Error in requesting DSAC API: {e}"
        }


# 主程序
def main():
    try: 
      retData =  request_dsacapi("ReportDefineApi/GetReportDefine", {"RptCode":"OrderSaleRpt","Dimession":"ProductLine","UserCode":"B5251"},method="POST") 
      print(retData["IsSuccess"])
    except Exception as e:
        print(e)
              
if __name__ == "__main__":
    main()