# 大客户项目机会管理系统 (MVP)

云基础设施销售团队大客户机会管理系统 MVP 后端。

## 技术栈

- **Python**: 3.12
- **Web Framework**: FastAPI 0.115.0
- **ORM**: SQLAlchemy 2.0.34
- **Migration**: Alembic 1.13.2
- **Database**: PostgreSQL 15
- **Auth**: JWT (python-jose, passlib)

## 数据表 (6张)

1. **users** - 用户表
2. **accounts** - 客户表
3. **opportunities** - 机会表
4. **stage_history** - 阶段历史表
5. **action_plans** - 行动计划表
6. **meeting_notes** - 会议纪要表

## API 列表 (14个)

1. **登录** - `POST /api/auth/login`
2. **创建客户** - `POST /api/accounts/`
3. **客户列表** - `GET /api/accounts/`
4. **创建机会** - `POST /api/opportunities/`
5. **机会列表** - `GET /api/opportunities/`
6. **机会详情** - `GET /api/opportunities/{id}`
7. **更新机会金额** - `PATCH /api/opportunities/{id}/amount`
8. **推进阶段** - `POST /api/opportunities/{id}/advance`
9. **创建行动计划** - `POST /api/opportunities/{id}/action-plans`
10. **记录会议纪要** - `POST /api/opportunities/{id}/meeting-notes`
11. **漏斗统计** - `GET /api/funnel/`
12. **关闭机会** - `POST /api/opportunities/{id}/close`
13. **历史记录查询** - `GET /api/opportunities/{id}/history`
14. **健康检查** - `GET /health`

## 阶段状态机

- **阶段顺序**: lead → qualified → proposal → negotiation → won/lost
- **规则**:
  - won/lost 后禁止继续推进
  - 进入 proposal 前必须填写预计金额

## 简化 RBAC

- **sales**: 只能操作自己创建的机会
- **manager**: 可查看全部

## 快速开始

### 使用 Dockerfile

```bash
# 构建镜像
docker build -t opportunity-system .

# 运行容器
docker run -d -p 18111:8000 --name docker-question-111 opportunity-system

# 查看日志
docker logs -f docker-question-111
```

服务地址:
- API: http://127.0.0.1:18111
- API 文档: http://127.0.0.1:18111/docs
- OpenAPI Schema: http://127.0.0.1:18111/openapi.json

### 健康检查

```bash
curl http://127.0.0.1:18111/health
```

## 测试账号

| 角色 | 用户名 | 密码 | 姓名 |
|------|--------|------|------|
| sales | sales1 | sales123 | 张三 |
| sales | sales2 | sales123 | 李四 |
| manager | manager1 | manager123 | 王经理 |

## curl 示例

### 1. 登录

```bash
curl -X POST "http://127.0.0.1:18111/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=sales1&password=sales123"
```

### 2. 健康检查

```bash
curl "http://127.0.0.1:18111/health"
```

### 3. 创建客户

```bash
TOKEN="你的token"
curl -X POST "http://127.0.0.1:18111/api/accounts/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "华为技术",
    "industry": "通信设备",
    "contact_name": "余承东",
    "contact_email": "yuchengdong@huawei.com",
    "contact_phone": "13900139000",
    "address": "深圳市龙岗区坂田华为基地",
    "description": "全球领先的ICT基础设施和智能终端提供商"
  }'
```

### 4. 客户列表

```bash
TOKEN="你的token"
curl -H "Authorization: Bearer $TOKEN" \
  "http://127.0.0.1:18111/api/accounts/"
```

### 5. 创建机会

```bash
TOKEN="你的token"
curl -X POST "http://127.0.0.1:18111/api/opportunities/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "华为2025云数据中心建设",
    "account_id": 1,
    "description": "华为新建云数据中心基础设施采购"
  }'
```

### 6. 机会列表

```bash
TOKEN="你的token"
curl -H "Authorization: Bearer $TOKEN" \
  "http://127.0.0.1:18111/api/opportunities/"
```

### 7. 机会详情

```bash
TOKEN="你的token"
OPPORTUNITY_ID=1
curl -H "Authorization: Bearer $TOKEN" \
  "http://127.0.0.1:18111/api/opportunities/$OPPORTUNITY_ID"
```

### 8. 更新机会金额

```bash
TOKEN="你的token"
OPPORTUNITY_ID=1
curl -X PATCH "http://127.0.0.1:18111/api/opportunities/$OPPORTUNITY_ID/amount" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"estimated_amount": 8000000.00}'
```

### 9. 推进阶段

```bash
TOKEN="你的token"
OPPORTUNITY_ID=1
curl -X POST "http://127.0.0.1:18111/api/opportunities/$OPPORTUNITY_ID/advance" \
  -H "Authorization: Bearer $TOKEN"
```

### 10. 创建行动计划

```bash
TOKEN="你的token"
OPPORTUNITY_ID=1
curl -X POST "http://127.0.0.1:18111/api/opportunities/$OPPORTUNITY_ID/action-plans" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "客户拜访",
    "description": "拜访华为采购部门，了解详细需求",
    "due_date": "2026-05-15"
  }'
```

### 11. 记录会议纪要

```bash
TOKEN="你的token"
OPPORTUNITY_ID=1
curl -X POST "http://127.0.0.1:18111/api/opportunities/$OPPORTUNITY_ID/meeting-notes" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "华为项目第一次沟通会",
    "meeting_date": "2026-05-05",
    "attendees": "张三、李四、王五",
    "summary": "讨论了数据中心建设方案，客户对价格较为敏感",
    "action_items": "1. 提供详细报价单 2. 安排技术演示",
    "next_steps": "下周安排技术团队进行现场考察"
  }'
```

### 12. 关闭机会 (赢单/输单)

```bash
TOKEN="你的token"
OPPORTUNITY_ID=1

curl -X POST "http://127.0.0.1:18111/api/opportunities/$OPPORTUNITY_ID/close" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "stage": "won",
    "close_reason": "价格优势明显，技术方案符合要求"
  }'
```

### 13. 历史记录查询

```bash
TOKEN="你的token"
OPPORTUNITY_ID=1
curl -H "Authorization: Bearer $TOKEN" \
  "http://127.0.0.1:18111/api/opportunities/$OPPORTUNITY_ID/history"
```

### 14. 漏斗统计

```bash
TOKEN="你的token"
curl -H "Authorization: Bearer $TOKEN" \
  "http://127.0.0.1:18111/api/funnel/"
```

## 验收流程

### 销售流程

1. **登录** - 使用 sales1/sales123 登录获取 token
2. **创建客户** - 新建一个客户
3. **创建机会** - 为该客户创建一个机会
4. **更新金额** - 为机会设置预计金额（必须 > 0）
5. **推进阶段** - 从 lead → qualified → proposal → negotiation
6. **创建行动计划** - 添加下一步行动
7. **记录会议纪要** - 记录一次会议
8. **关闭机会** - 标记为 won

### 主管查看

1. **登录** - 使用 manager1/manager123 登录
2. **查看漏斗统计** - 观察 won 数量增加

## License

MIT