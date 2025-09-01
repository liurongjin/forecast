from fastapi import APIRouter, Depends
import pandas as pd 

import localforecast.linearregression as linearregression
from module.author_module import validate_token
from module.bizresult_module import BizResult

router = APIRouter()

#linearregression模型数据训练
#df数据格式是否包含标识唯一列unique_id,时间列：ds 和数值列；y
#测试数据地址  "dataurl":"https://datasets-nixtla.s3.amazonaws.com/air-passengers.csv"
@router.post("/linearregressionapi/trainmodel", dependencies=[Depends(validate_token)]            
             ,summary="linearregression模型数据训练"
             ,description="测试数据地址的数据格式是否包含标识唯一列unique_id,时间列：ds 和数值列；y\n\r测试数据地址 https://datasets-nixtla.s3.amazonaws.com/air-passengers.csv")
async def trainmodel(data: dict):
                     #,response_model=BizResult):
    # 从JSON数据中提取URL
    try:
        dataurl = data.get('dataurl')
        if not dataurl:
              return BizResult(IsSuccess=False,Message="缺少数据URL")  
           
        df = pd.read_csv(dataurl)
        if df is None:
            return BizResult(IsSuccess=False,Message="加载数据失败")  
        else:
            return linearregression.train(df)
    except Exception as e:
        return  BizResult(IsSuccess=False,Message=str(e))  
    
#linearregression模型数据训练
@router.post("/linearregressionapi/predict", dependencies=[Depends(validate_token)] 
             ,response_model=BizResult
             ,summary="linearregression模型数据预测"
             ,description="预测期数:period")
async def predict(data:dict):
     period = data.get('period')
     ret = linearregression.predict(period)      
     return ret.AdapterApi()
 
     
       
    