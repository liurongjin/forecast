from fastapi import FastAPI
from pydantic import BaseModel
from typing import Any, Optional 
from dataclasses import dataclass
from pydantic import BaseModel, Field 
import pandas as pd
 
#约束返回的数据格式
@dataclass
class BizResult:
    IsSuccess: bool  
    Message:Optional[str] = None 
    Data:  Optional[Any]  = None
    TotalSize:Optional[int]  = None
    PageIndex:Optional[int]  = None
    PageSize:Optional[int]   = None  

    def __init__(self, IsSuccess: bool = True, Message: str = "", TotalSize: int = 0,
                 PageIndex: int = 0, PageSize: int = 0, Data: Any = None):
        self.IsSuccess = IsSuccess
        self.Message = Message
        self.TotalSize = TotalSize
        self.PageIndex = PageIndex
        self.PageSize = PageSize
        self.Data = Data

    # #用于对BizResult结果集Data进行序列化处理，使之符合API接口规范
    def AdapterApi(self):
        ret = BizResult()
        ret.IsSuccess = self.IsSuccess
        ret.Message = self.Message
        ret.TotalSize = self.TotalSize
        ret.PageIndex = self.PageIndex
        ret.PageSize = self.PageSize
        
        # 确保 Data 是可以序列化为 JSON 的格式
        try:
            if isinstance(self.Data, pd.DataFrame):
                preds_list = self.Data.to_dict(orient='records')  # 转换为字典列表
            elif hasattr(self.Data, 'tolist'):
                preds_list = self.Data.tolist()  # 转换为列表
            else:
                preds_list = self.Data  # 直接使用原始数据

            ret.Data = preds_list

        except Exception as e:
            ret.IsSuccess = False
            ret.Message = f"数据序列化失败: {str(e)}"
            ret.Data = None  # 或者可以设置为一个空列表 []

        return ret