from fastapi import FastAPI
from router.linearregressionapi import router as linearregressionapi  # 引入 arimaapi.py 中的路由
from router.neuralforecastapi import router as neuralforecastapi
from router.prophetforecastapi import router as prophetforecastapi

apisvr = FastAPI()

@apisvr.get("/api/health")
async def hello():
    return {"ok"} 

# 将 linearregressionapi 的路由添加到主应用中
apisvr.include_router(linearregressionapi)

# 将 neuralforecastapi 的路由添加到主应用中
apisvr.include_router(neuralforecastapi)

# 将 neuralforecastapi 的路由添加到主应用中
apisvr.include_router(prophetforecastapi)


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(apisvr, host="127.0.0.1", port=8000)
    #执行命令  uvicorn apisvr:apisvr --reload --port 8000 --host 127.0.0.1
    