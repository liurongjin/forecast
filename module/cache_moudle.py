from datetime import datetime  
import os

#定义缓存类型
cachetypelist = {"model":"pkl","data":"csv"}

class cacheumodule:    

    #获取模型文件路径
    def get_modelfilepath(modelname:str):
        modelfilepath = os.getcwd()
        fullfilename = os.path.join(modelfilepath,modelname,'model.pkl')
        return fullfilename 
 

    #读取本地数据缓存文件名
    # cachetype:缓存类型 modlel:模型缓存 data:数据缓存
    # freq:缓存周期默认为当天Day:D,小时Hour 为H,当月Month:M,当年Year:Y
    # key:缓存文件名关键字，避免不同类型重复，增加唯一性
    def get_cachefullfilename(cachetype:str,key:str,freq:str='D')->str:

        if cachetype in cachetypelist == False:
            return None
        
        datafilepath = os.getcwd()
        if freq == 'H':
            subfix = datetime.now().strftime('%Y%m%d%H')  
        elif freq == 'M':
            subfix = datetime.now().strftime('%Y%m')
        elif freq == 'Y':
            subfix = datetime.now().strftime('%Y')
        else:
            subfix = datetime.now().strftime('%Y%m%d')

        fullfilename = os.path.join(datafilepath,'cache',cachetype,f'{key}{subfix}.{cachetypelist[cachetype]}')  
        return fullfilename
    

    #读取本地数据cvs缓存文件，如果存在历史文件，删除历史文件
    def get_cache(cachetype:str,key:str,freq:str='D')->str:

        if cachetype in cachetypelist == False:
            return None 
        try:             
            fullfilename = cacheumodule.get_cachefullfilename(cachetype,key) 
            isexistfile = os.path.exists(fullfilename)
            if isexistfile == False:
                savePath = os.path.dirname(fullfilename)
                #删除文件夹下所有文件开头含有key的文件
                if os.path.exists(savePath):
                    for file in os.listdir(savePath):  
                        #判断文件名开头是否包含key
                        if file.startswith(key):        
                            os.remove(os.path.join(savePath,file))
                else:
                    os.mkdir(savePath) 
                return None
            
            else:
                return fullfilename
        
        except Exception as e:
            return None
        #读取本地数据cvs缓存文件，如果存在历史文件，删除历史文件
    def remove_cache(cachetype:str,key:str,freq:str='D')->str:

        if cachetype in cachetypelist == False:
           return None
                  
        try:             
            fullfilename = cacheumodule.get_cachefullfilename(cachetype,key) 
            isexistfile = os.path.exists(fullfilename)
            if isexistfile == False:
                savePath = os.path.dirname(fullfilename)
                #删除文件夹下所有文件开头含有key的文件
                if os.path.exists(savePath):
                    for file in os.listdir(savePath):  
                        #判断文件名开头是否包含key
                        if file.startswith(key):        
                            os.remove(os.path.join(savePath,file))
                else:
                    os.mkdir(savePath) 
                return None
            
            else:
                return None
        
        except Exception as e:
            return str(e)