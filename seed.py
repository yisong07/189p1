import asyncio
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import User, UserRole, Account, Opportunity, OpportunityStage, StageHistory
from app.auth import get_password_hash
from decimal import Decimal


def seed_users(db: Session):
    if db.query(User).filter(User.username == "sales1").first():
        print("测试用户已存在，跳过创建")
        return
    
    sales1 = User(
        username="sales1",
        email="sales1@example.com",
        hashed_password=get_password_hash("sales123"),
        full_name="张三",
        role=UserRole.SALES,
        is_active="true"
    )
    
    sales2 = User(
        username="sales2",
        email="sales2@example.com",
        hashed_password=get_password_hash("sales123"),
        full_name="李四",
        role=UserRole.SALES,
        is_active="true"
    )
    
    manager = User(
        username="manager1",
        email="manager1@example.com",
        hashed_password=get_password_hash("manager123"),
        full_name="王经理",
        role=UserRole.MANAGER,
        is_active="true"
    )
    
    db.add_all([sales1, sales2, manager])
    db.flush()
    
    print(f"创建测试用户:")
    print(f"  - 销售 (sales1/sales123): 张三")
    print(f"  - 销售 (sales2/sales123): 李四")
    print(f"  - 经理 (manager1/manager123): 王经理")
    
    return sales1, sales2, manager


def seed_accounts_and_opportunities(db: Session, sales1: User, sales2: User):
    account1 = Account(
        name="阿里巴巴集团",
        industry="互联网",
        contact_name="张勇",
        contact_email="zhangyong@alibaba.com",
        contact_phone="13800138001",
        address="杭州市余杭区文一西路969号",
        description="大型互联网企业，云基础设施需求旺盛",
        owner_id=sales1.id
    )
    
    account2 = Account(
        name="腾讯科技",
        industry="互联网",
        contact_name="马化腾",
        contact_email="pony@tencent.com",
        contact_phone="13800138002",
        address="深圳市南山区科技园",
        description="知名互联网公司，游戏和社交业务",
        owner_id=sales1.id
    )
    
    account3 = Account(
        name="字节跳动",
        industry="互联网",
        contact_name="张一鸣",
        contact_email="zhangyiming@bytedance.com",
        contact_phone="13800138003",
        address="北京市海淀区中关村",
        description="新兴科技巨头，短视频业务",
        owner_id=sales2.id
    )
    
    db.add_all([account1, account2, account3])
    db.flush()
    
    print(f"\n创建测试客户:")
    print(f"  - 阿里巴巴集团 (sales1)")
    print(f"  - 腾讯科技 (sales1)")
    print(f"  - 字节跳动 (sales2)")
    
    opp1 = Opportunity(
        name="阿里巴巴2025云服务扩容",
        account_id=account1.id,
        owner_id=sales1.id,
        stage=OpportunityStage.NEGOTIATION,
        estimated_amount=Decimal("5000000.00"),
        description="阿里云基础设施扩容项目，涉及服务器、存储、网络等"
    )
    
    opp2 = Opportunity(
        name="腾讯游戏云部署",
        account_id=account2.id,
        owner_id=sales1.id,
        stage=OpportunityStage.PROPOSAL,
        estimated_amount=Decimal("3000000.00"),
        description="新游戏项目的云基础设施部署"
    )
    
    opp3 = Opportunity(
        name="字节跳动AI算力采购",
        account_id=account3.id,
        owner_id=sales2.id,
        stage=OpportunityStage.WON,
        estimated_amount=Decimal("10000000.00"),
        description="AI训练所需的GPU服务器采购",
        close_reason="价格优势明显，服务响应及时"
    )
    
    opp4 = Opportunity(
        name="阿里巴巴数据中心建设",
        account_id=account1.id,
        owner_id=sales1.id,
        stage=OpportunityStage.LEAD,
        estimated_amount=None,
        description="新建数据中心项目初期接触"
    )
    
    db.add_all([opp1, opp2, opp3, opp4])
    db.flush()
    
    print(f"\n创建测试机会:")
    print(f"  - 阿里巴巴2025云服务扩容 (negotiation, 500万)")
    print(f"  - 腾讯游戏云部署 (proposal, 300万)")
    print(f"  - 字节跳动AI算力采购 (won, 1000万)")
    print(f"  - 阿里巴巴数据中心建设 (lead, 未定价)")
    
    stage_history1 = StageHistory(
        opportunity_id=opp3.id,
        from_stage=OpportunityStage.NEGOTIATION,
        to_stage=OpportunityStage.WON,
        changed_by=sales2.id,
        reason="客户确认合同，正式签约"
    )
    
    db.add(stage_history1)
    db.commit()
    
    print(f"\n种子数据创建完成!")


def main():
    db = SessionLocal()
    try:
        print("=" * 50)
        print("开始创建种子数据...")
        print("=" * 50)
        
        sales1, sales2, manager = seed_users(db)
        seed_accounts_and_opportunities(db, sales1, sales2)
        
        print("\n" + "=" * 50)
        print("种子数据创建成功!")
        print("=" * 50)
        
    except Exception as e:
        print(f"创建种子数据失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    main()
