from svc.dascsvc import GetFCMonthInvSaleDataAsync,GetFCKeyInvSaleDataDtlsAsync
import numpy as np
import pandas as pd 
from localforecast.linearregression import train as linetrain

from mlforecast import MLForecast
from mlforecast.target_transforms import Differences
from sklearn.linear_model import LinearRegression 
from module.bizresult_module import BizResult
from module.cache_moudle import cacheumodule as  cacheutil
from module.util_module import toolsutil as toolsutil
import matplotlib.pyplot as plt
 
# 训练线性回归模型
def TrainKeyInvModelLinearRegression(period:int,isCache:bool=True):
      
    params = {"GteOrderTime":"2022-01-01","LtOrderTime":"2025-01-01","CustomerCode":"XSTM","DataSource":"EBIZODR"}    
   
    # 获取销售数据
    ret = GetFCKeyInvSaleDataDtlsAsync(params)
    #返回字段："IYear","IMonth","IDay","InvCode","Quantity","Stock","BMoney","CategoryProductLine","CategoryLineType"
    # ,"IsStockup","IsKey","IsGroup","IsAlone","Category","RetailPrice"

    if ret.IsSuccess == False:
        print(ret.Message)
        return 
        
    df = ret.Data
    # 将 Quantity Stock RetailPrice BMoney列的Decimal类型转换为浮点数特征
    decimal_columns = ['Quantity', 'Stock', 'RetailPrice', 'BMoney']
    df[decimal_columns] = df[decimal_columns].astype(float)

    # 将布尔特征转换为整数
    # bool_columns = ['IsStockup', 'IsKey', 'IsGroup', 'IsAlone', 'IsOutOrder']
    # df[bool_columns] = df[bool_columns].astype(int)

    # One-Hot Encoding
    # category_columns = ['CategoryProductLine', 'CategoryLineType']
    # df = pd.get_dummies(df, columns=category_columns, drop_first=True) 

    # unique_id ds,y
    # 将年份和月份转换为日期列ds 将quantity列重命名为y 使用产品代码作为 unique_id 
    df['ds'] = pd.to_datetime(df['IYear'].astype(str) + '-' + df['IMonth'].astype(str) + '-'+ df['IDay'].astype(str) )  
    df = df.rename(columns={'InvCode': 'unique_id', 'Quantity': 'y'})

    #只取用于线性回归的预测的列
    dftrain = df[['unique_id','ds','y']]  

    # 查询是否存在该预测模型
    params["method"] = "TrainKeyInvModelLinearRegression" 
    strMd5 = toolsutil.get_md5_from_dict(params)
    # 判断是否读取模型缓存,如果否则清除模型缓存
    if isCache ==False: 
        msg = cacheutil.remove_cache("model",strMd5)
        if msg != None:
           print(msg)
           return           

    modelfile = None
    if isCache: 
        modelfile = cacheutil.get_cache("model",strMd5)
        
    if modelfile == None:
        modelRet = linetrain(dftrain)  
        if modelRet.IsSuccess:
            modelfile  = modelRet.Data 
        else:
            print(modelRet.Message)
            return
 
    
    #数据预测
    fcst = MLForecast.load(modelfile)
    dfpredic = fcst.predict(period)

    
    #显示评估结果
    # 合并训练数据和预测结果
    df_combined = pd.merge(dftrain, dfpredic, on='ds', how='outer', suffixes=('', '_pred'))

    # 可视化
    plt.figure(figsize=(12, 6))
    plt.plot(df_combined['ds'], df_combined['y'], label='训练数据', marker='o')
    plt.plot(df_combined['ds'], df_combined['y_pred'], label='预测结果', marker='x', linestyle='--')
    plt.title('训练数据与预测结果拟合评估')
    plt.xlabel('日期')
    plt.ylabel('值')
    plt.legend()
    plt.grid()
    plt.show()

   
     
    

if __name__ == '__main__':
    TrainKeyInvModelLinearRegression(3)