from fastapi import APIRouter, Depends
import pandas as pd 

import localforecast.neuralforecast as neuralforecast
from module.author_module import validate_token
from module.bizresult_module import BizResult
import os 

router = APIRouter()

#neuralforecast模型数据训练
#df数据格式是否包含标识唯一列unique_id,时间列：ds 和数值列；y
#测试数据地址  "dataurl":"https://datasets-nixtla.s3.amazonaws.com/air-passengers.csv"
@router.post("/neuralforecastapi/trainmodel", dependencies=[Depends(validate_token)]            
             ,summary="neuralforecast模型数据训练"
             ,description="测试数据地址的数据格式是否包含标识唯一列unique_id,时间列：ds 和数值列；y"\
             "\n\r测试数据地址https://raw.githubusercontent.com/ourownstory/neuralprophet-data/main/datasets/")
async def trainmodel(data: dict): 
    # 从JSON数据中提取URL
    try:
        dataurl = data.get('dataurl')
        if not dataurl:
              return BizResult(IsSuccess=False,Message="缺少数据URL")  
        #测试使用代码 
        ercoturl = os.path.join(dataurl +  "multivariate/load_ercot_regions.csv")
        df_ercot = pd.read_csv(ercoturl)
        df_ercot_y = pd.read_csv(os.path.join(dataurl + "energy/load_ercot.csv"))
        df_ercot['y'] = df_ercot_y['y']
        df = df_ercot.reset_index(drop=True)
        df['unique_id'] = 'ERCOT'

      
        # 正式运行时使用
        # df = pd.read_csv(dataurl)
        if df is None:
            return BizResult(IsSuccess=False,Message="加载数据失败")  
        else:
            return neuralforecast.train(df)
    except Exception as e:
        return  BizResult(IsSuccess=False,Message=str(e))  
    
# #neuralforecast模型数据训练
# @router.post("/neuralforecastapi/predict", dependencies=[Depends(validate_token)] 
#              ,response_model=BizResult
#              ,summary="neuralforecast模型数据预测"
#              ,description="预测期数:period")
# async def predict(data:dict):
#      period = data.get('period')
#      ret = neuralforecast.predict(period)      
#      return ret.AdapterApi()
 
     
       
    