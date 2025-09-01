from datetime import datetime
from textwrap import dedent

import pandas as pd 

from matplotlib.dates import relativedelta
from module.bizresult_module import BizResult
from module.clickhouse_module import clickhouseutil as dbclient 
from module.util_module import toolsutil as toolsutil
from module.cache_moudle import cacheumodule as cacheutil

#查询月度库存销售数据,isCache本地缓存查询数据，按天返回月度库存销售数据
#字段返回列参数参考columns
def GetFCMonthInvSaleDataAsync(params:dict,isCache:bool=True)->BizResult:

    if 'GteOrderTime' in params == False or 'LtOrderTime' in params == False or 'DataSource' in params == False or 'CustomerCode' in params == False:
      return BizResult(IsSuccess=False,Message="参数错误")   
       
    try:       
        preGteOrderTime = datetime.strptime(params['GteOrderTime'], '%Y-%m-%d') + relativedelta(months=-1)
        preLtOrderTime =  datetime.strptime(params['LtOrderTime'], '%Y-%m-%d') + relativedelta(months=-1)

         #定义返回数据的列名
        columns = ['IYear','IMonth','InvCode','Quantity','Stock','BMoney','CategoryProductLine','CategoryLineType','IsStockup','IsKey','IsGroup','IsAlone','IsOutOrder','Category','RetailPrice']      

        params["method"] = "GetFCMonthInvSaleDataAsync"
        strMd5 = toolsutil.get_md5_from_dict(params)
        
        
        if isCache:          
          #从缓存中获取数据
          retFile = cacheutil.get_cachefullfilename("data", strMd5)
          if retFile != None:
            data = pd.read_csv(retFile)
            return BizResult(IsSuccess=True,Data=data)

        #定义查询SQL
        strQuerySql = dedent( f"""with statsaledata as(
        select osd.IYear,osd.IMonth,osd.InvCode,sum(osd.Quantity) Quantity, sum(osd.BMoney) BMoney
            from OrderSaleData osd  
        where osd.OrderTime  >= '{ datetime.strptime(params['GteOrderTime'], '%Y-%m-%d')}'  
            and osd.OrderTime <  '{ datetime.strptime(params['LtOrderTime'], '%Y-%m-%d')}' 
            and osd.DataSource = '{params['DataSource']}'
            and osd.CustomerCode = '{params['CustomerCode']}'
        group by  osd.IYear,osd.IMonth,osd.InvCode 
        ),statstockdata  AS (
        select   esv.IYear,esv.IMonth,esv.InvCode,sum(esv.Quantity) Stock
        from EstimateSummaryV2 esv
        where  esv.StageDate >= '{preGteOrderTime.strftime('%Y%m%d')}' and esv.StageDate<'{preLtOrderTime.strftime('%Y%m%d')}' and esv.MegerWhCode in('CK','BF') 
        group by esv.IYear,esv.IMonth,esv.InvCode 
        )
        select sd.IYear IYear,sd.IMonth IMonth,sd.InvCode InvCode,sd.Quantity Quantity,st.Stock Stock, sd.BMoney BMoney
        ,i.CategoryProductLine CategoryProductLine,i.CategoryLineType CategoryLineType,i.IsStockup IsStockup,i.IsKey IsKey,i.IsGroup IsGroup,i.IsAlone IsAlone,i.IsOutOrder IsOutOrder,i.Category Category, i.RetailPrice RetailPrice
        from statsaledata sd inner join Inventory  i    on i.InvCode  = sd.InvCode  
        LEFT join statstockdata st on st.IYear = sd.IYear and st.IMonth = sd.IMonth  and st.InvCode = sd.InvCode
        order by sd.IYear,sd.IMonth asc  """)
       
        retdata = dbclient.query(strQuerySql,columns)  
        #retdata = dbclient.query(strQuerySql)

        if isCache and retdata.IsSuccess:          
          #将数据保存到缓存文件
          retdata.Data.to_csv(cacheutil.get_cachecsvfullfilename(strMd5), index=False, encoding='utf-8')

        return retdata
      
    except Exception as e:
        return BizResult(IsSuccess=False,Message=str(e)) 
    

#查询月度库存销售数据,isCache本地缓存查询数据，按天返回月度库存销售数据
#字段返回列参数参考columns
def GetFCKeyInvSaleDataDtlsAsync(params:dict,isCache:bool=True)->BizResult:

    if 'GteOrderTime' in params == False or 'LtOrderTime' in params == False or 'DataSource' in params == False or 'CustomerCode' in params == False:
      return BizResult(IsSuccess=False,Message="参数错误")   
       
    #定义返回数据的列名
    columns = ["IYear","IMonth","IDay","InvCode","Quantity","Stock","BMoney","CategoryProductLine","CategoryLineType","IsStockup","IsKey","IsGroup","IsAlone","Category","RetailPrice"]      

    try:       
        preGteOrderTime = datetime.strptime(params['GteOrderTime'], '%Y-%m-%d') + relativedelta(months=-1)
        preLtOrderTime =  datetime.strptime(params['LtOrderTime'], '%Y-%m-%d') + relativedelta(months=-1)
        
        params["method"] = "GetFCKeyInvSaleDataDtlsAsync" 
        strMd5 = toolsutil.get_md5_from_dict(params)
        
        if isCache:          
          #从缓存中获取数据
          retFile = cacheutil.get_cache("data",strMd5)
          if retFile != None:
            data = pd.read_csv(retFile)
            return BizResult(IsSuccess=True,Data=data)
          
        #筛选关键产品  
        strSql = dedent( f"""with inventoryfilter AS (select ft.InvCode ,ft.Maintainer,ft.CategoryProductLine,ft.CategoryLineType,ft.Category
 ,ft.IsStockup,ft.IsKey,ft.IsGroup,ft.IsAlone,ft.RetailPrice 
  from Inventory ft 
    where ft.IsOutOrder = 0 and  (ft.IsKey = 1 or ft.IsGroup = 1 or ft.IsAlone = 1)), 
statsaledata as(
   select  osd.IYear,osd.IMonth,osd.IDay,osd.InvCode,sum(osd.Quantity) Quantity, sum(osd.BMoney) BMoney
    from OrderSaleData osd  inner join inventoryfilter ft on ft.InvCode = osd.InvCode
     where osd.OrderTime  >= '{ datetime.strptime(params['GteOrderTime'], '%Y-%m-%d')}'  
       and osd.OrderTime <  '{ datetime.strptime(params['LtOrderTime'], '%Y-%m-%d')}' 
       and osd.DataSource = '{params['DataSource']}'
        group by osd.IYear,osd.IMonth,osd.IDay,osd.InvCode),
statstockdata  AS (
    select  esv.IYear,esv.IMonth,esv.InvCode,sum(esv.Quantity) Stock
        from EstimateSummaryV2 esv inner join inventoryfilter ft on ft.InvCode = esv.InvCode
    where  esv.StageDate >= '{preGteOrderTime.strftime('%Y-%m-%d')}'
      and esv.StageDate<'{preLtOrderTime.strftime('%Y-%m-%d')}'
      and esv.MegerWhCode in('CK','BF') 
        group by esv.IYear,esv.IMonth,esv.InvCode)
  select osd.IYear IYear,osd.IMonth IMonth,osd.IDay IDay,osd.InvCode InvCode,osd.Quantity Quantity,st.Stock Stock, osd.BMoney BMoney
        ,ft.CategoryProductLine CategoryProductLine,ft.CategoryLineType CategoryLineType,ft.IsStockup IsStockup,ft.IsKey IsKey,ft.IsGroup IsGroup,ft.IsAlone IsAlone,ft.Category Category, ft.RetailPrice RetailPrice
        from statsaledata osd inner join inventoryfilter ft on ft.InvCode  = osd.InvCode  
        LEFT join statstockdata st on st.IYear = osd.IYear and st.IMonth = osd.IMonth  and st.InvCode = osd.InvCode      
        order by osd.IYear,osd.IMonth,osd.IDay asc """)
            #全量数据
#           strSql = dedent( f"""with  statsaledata as(
#    select  osd.IYear,osd.IMonth,osd.IDay,osd.InvCode,sum(osd.Quantity) Quantity, sum(osd.BMoney) BMoney
#     from OrderSaleData osd  
#      where osd.OrderTime  >= '{ datetime.strptime(params['GteOrderTime'], '%Y-%m-%d')}'  
#        and osd.OrderTime <  '{ datetime.strptime(params['LtOrderTime'], '%Y-%m-%d')}' 
#        and osd.DataSource = '{params['DataSource']}'
#         group by osd.IYear,osd.IMonth,osd.IDay,osd.InvCode),
# statstockdata  AS (
#     select  esv.IYear,esv.IMonth,esv.InvCode,sum(esv.Quantity) Stock
#         from EstimateSummaryV2 esv 
#     where  esv.StageDate >= '{preGteOrderTime.strftime('%Y-%m-%d')}'
#       and esv.StageDate<'{preLtOrderTime.strftime('%Y-%m-%d')}'
#       and esv.MegerWhCode in('CK','BF') 
#         group by esv.IYear,esv.IMonth,esv.InvCode)
#   select osd.IYear IYear,osd.IMonth IMonth,osd.IDay IDay,osd.InvCode InvCode,osd.Quantity Quantity,st.Stock Stock, osd.BMoney BMoney
#         ,ft.CategoryProductLine CategoryProductLine,ft.CategoryLineType CategoryLineType,ft.IsStockup IsStockup,ft.IsKey IsKey,ft.IsGroup IsGroup,ft.IsAlone IsAlone,ft.Category Category, ft.RetailPrice RetailPrice
#         from statsaledata osd inner join Inventory ft on ft.InvCode  = osd.InvCode  
#         LEFT join statstockdata st on st.IYear = osd.IYear and st.IMonth = osd.IMonth  and st.InvCode = osd.InvCode      
#         order by osd.IYear,osd.IMonth,osd.IDay asc """) 
       
        retdata = dbclient.query(strSql,columns)  

        if isCache and retdata.IsSuccess:          
          #将数据保存到缓存文件
          retdata.Data.to_csv(cacheutil.get_cachefullfilename("data",strMd5), index=False, encoding='utf-8')

        return  retdata
      
    except Exception as e:
        return BizResult(IsSuccess=False,Message=str(e)) 