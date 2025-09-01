# Python
import pandas as pd
from prophet import Prophet
from module.bizresult_module import BizResult
from module.cache_moudle import cacheumodule as cacheutil
from prophet.plot import plot_plotly, plot_components_plotly
import pickle
from typing import List



#定义模型名称：线性回归模型
ModelName = "ProphetLinearRegression"      
 
#直接输入数据，选取模型，定义模型参数训练数据,返回训练模型保存的文件路径
#df数据格式是否包含时间列：ds 和数值列；y
def train(df:pd.DataFrame)->BizResult: 
    try:
        #检测df是否有且仅包含unique_id,时间列：ds 和数值列；y 
        required_columns = { 'ds', 'y'} 
        if set(df.columns) != required_columns:
           return BizResult(IsSuccess=False, Message="DataFrame must contain only  'ds', and 'y' columns")

        # # 删除各列中存在空值的行
        # df = df.dropna()

        # # 将数据列ds时间列转换为日期格式
        # df['ds'] = pd.to_datetime(df['ds'])      
       

        fcst = Prophet()
        fcst.fit(df)

        # 预测未来predictperiod财期的数据
        future = fcst.make_future_dataframe(periods=365)
 

        forecast = fcst.predict(future)
        forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].tail()

        # fig1 = fcst.plot(forecast)

        # fig2 = fcst.plot_components(forecast)

        # plot_components_plotly(fcst, forecast)        

        #将训练模型保存到文件
        modelfilename = cacheutil.get_cachefullfilename("model",ModelName) 

        #保存模型
        with open(modelfilename, 'wb') as f:
          pickle.dump(fcst, f)
                
        return BizResult(IsSuccess=True,Data=forecast)  
                   
    except Exception as e:
       return BizResult(IsSuccess=False,Message=str(e))  


#预测数据，period为预测期数，及输出未来的时间序列数据要求
#['ds', 'yhat', 'yhat_lower', 'yhat_upper']
def predict(period:int)->BizResult:
    try:
        modelfilename = cacheutil.get_modelfilepath(ModelName)
        #将模型加载到内存
        # 加载模型
        with open('prophet_model.pkl', 'rb') as f:
            fcst = pickle.load(f)

        future = fcst.make_future_dataframe(periods=365)
        # future.tail()

        forecast = fcst.predict(future)
        forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].tail()
        #预测未来predictperiodw财期的数据
        # preds = fcst.predict(period).tail()        
        
        ret = BizResult(IsSuccess=True,Data=forecast)  
        return ret
    except Exception as e:
        return BizResult(IsSuccess=False,Message=str(e))  