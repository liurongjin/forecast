import pandas as pd
from clickhouse_driver import Client

from module.bizresult_module import BizResult 

#定义clickhouse的查询函数 注意通过Client连接到ClickHouse数据库用9000端口非8123端口
ckclient = Client(host='192.168.170.170', 
                    port='9000', 
                    user='dascuser', 
                    password='dascuser2024$', 
                    database='dasc202406')  

# 连接到 ClickHouse 数据库 Host=192.168.170.170;Port=8123;Database=dasc202406;Username=dascuser;Password=dascuser2024$
class clickhouseutil:   # 执行查询       
    def query(query:str,columns:dict=None)-> BizResult:
        try: 
            
            result =  ckclient.execute(query)
           
          
            # 如果输入的列名不为空，则使用输入的列名，否则使用查询结果的列名
            if columns != None:
                df = pd.DataFrame(result, columns=columns)
            else:
                df = pd.DataFrame(result) 
           
            # 关闭连接
            ckclient.disconnect()
            return BizResult(IsSuccess=True,Data=df)
        
        except Exception as e:
            return BizResult(IsSuccess=False,Message=str(e))
   