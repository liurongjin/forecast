from neuralforecast import NeuralForecast
from neuralforecast.models import NBEATS, NHITS
from neuralforecast.utils import AirPassengersDF
import pandas as pd
from module.bizresult_module import BizResult
from module.cache_moudle  import cacheumodule as  cacheutil

def train(df:pd.DataFrame)->BizResult: 
   try:
     #将df数据集，按时间顺序拆分测试数据集及验证数据集
     df = df.sort_values(by='ds')   
     horizon = len(df)
     #定义模型参数
     models = [NBEATS(input_size=2 * horizon, h=horizon, max_steps=100, enable_progress_bar=False)
              ,NHITS(input_size=2 * horizon, h=horizon, max_steps=100, enable_progress_bar=False)
               ]
     fcst = NeuralForecast(models=models, freq='ME')
     fcst.fit(df=df)
     #保存训练模型结果
     modelfileaname = cacheutil.get_modelfilepath('neuralforecast')
     fcst.save(modelfileaname) 
     

     return BizResult(IsSuccess=True,Data=modelfileaname)
   
   except Exception as e:
     return BizResult(IsSuccess=False,Message=str(e))  