from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import auth, health, accounts, opportunities, funnel

app = FastAPI(
    title="大客户项目机会管理系统",
    description="云基础设施销售团队大客户机会管理系统 MVP",
    version="1.0.0",
    openapi_tags=[
        {"name": "认证", "description": "用户登录和认证相关接口"},
        {"name": "健康检查", "description": "系统健康检查接口"},
        {"name": "客户", "description": "客户管理相关接口"},
        {"name": "机会", "description": "机会管理相关接口"},
        {"name": "漏斗统计", "description": "销售漏斗统计接口"},
    ]
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(health.router)
app.include_router(accounts.router)
app.include_router(opportunities.router)
app.include_router(funnel.router)


@app.get("/", tags=["根路径"])
def root():
    return {
        "name": "大客户项目机会管理系统",
        "version": "1.0.0",
        "docs": "/docs",
        "openapi": "/openapi.json"
    }
