import hashlib
import json
 
class toolsutil: 
      #输入字典，返回字典的MD5值
    def get_md5_from_dict(params:dict)->str:
        # 将字典按键排序并转换为 JSON 字符串
        sorted_params = json.dumps(params, sort_keys=True)        
        # 创建 MD5 哈希对象
        md5_hash = hashlib.md5()        
        # 更新哈希对象
        md5_hash.update(sorted_params.encode('utf-8'))        
        # 返回十六进制的哈希值
        return md5_hash.hexdigest()  
