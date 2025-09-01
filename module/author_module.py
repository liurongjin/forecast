from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2AuthorizationCodeBearer
from jose import JWTError, jwt
from jose.exceptions import ExpiredSignatureError, JWTClaimsError
from httpx import AsyncClient
from pydantic import BaseModel

# IdentityServer4 配置信息
ISSUER = "http://idserver.sinok8s.cn"  # IS4 的 Issuer 地址
AUDIENCE = "sinoapi"  # 资源名称（需与 IS4 配置匹配）
CLIENT_ID = "sino.client"  # 客户端 ID
JWKS_URL = f"{ISSUER}/.well-known/openid-configuration/jwks"  # JWKS 端点
Scope = "sinoapi"  # Scope

# 自动发现配置（获取 jwks_uri）
async def fetch_jwks_uri():
    async with AsyncClient() as client:
        discovery_url = f"{ISSUER}/.well-known/openid-configuration"
        response = await client.get(discovery_url)
        config = response.json()
        return config["jwks_uri"]

# 获取 JWKS 公钥
async def get_jwks():
    jwks_uri = await fetch_jwks_uri()
    async with AsyncClient() as client:
        response = await client.get(jwks_uri)
        return response.json()

# OAuth2 鉴权方案
oauth2_scheme = OAuth2AuthorizationCodeBearer(
    authorizationUrl=f"{ISSUER}/connect/authorize",
    tokenUrl=f"{ISSUER}/connect/token",
    scopes={"api": Scope}  # 根据需求定义 Scope
)

# 验证 JWT 令牌
async def validate_token(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无法验证凭证",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # 获取 JWKS 公钥
        jwks = await get_jwks()
        # 解码并验证令牌
        payload = jwt.decode(
            token,
            jwks,
            audience=AUDIENCE,
            issuer=ISSUER,
            algorithms=["RS256"],  # 根据 IS4 配置调整算法
            options={"verify_aud": True, "verify_iss": True}
        )
        # 可在此处添加额外声明检查（如 scope）
        # if "api" not in payload.get("scope", "").split():
        #     raise credentials_exception
        return payload
    except ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="令牌已过期")
    except JWTClaimsError as e:
        raise HTTPException(status_code=401, detail=f"声明无效: {str(e)}")
    except JWTError:
        raise credentials_exception

 
