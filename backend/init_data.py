"""初始化示例数据"""
from backend.models import init_db, SessionLocal, Project, Milestone
from datetime import datetime, timedelta

def init_sample_data():
    """初始化示例项目数据"""
    init_db()
    db = SessionLocal()
    
    try:
        # 检查是否已有数据
        if db.query(Project).count() > 0:
            print("数据库已有数据，跳过初始化")
            return
        
        # 创建示例项目
        projects_data = [
            {
                "name": "LayerZero",
                "chain": "ethereum",
                "description": "LayerZero 跨链协议空投",
                "status": "active"
            },
            {
                "name": "ZkSync",
                "chain": "zksync",
                "description": "ZkSync Era 空投",
                "status": "active"
            },
            {
                "name": "Starknet",
                "chain": "starknet",
                "description": "Starknet 空投",
                "status": "active"
            },
            {
                "name": "Base",
                "chain": "base",
                "description": "Base Layer2 空投",
                "status": "active"
            },
            {
                "name": "Scroll",
                "chain": "scroll",
                "description": "Scroll zkEVM 空投",
                "status": "active"
            },
            {
                "name": "Linea",
                "chain": "linea",
                "description": "Linea zkEVM 空投",
                "status": "active"
            },
        ]
        
        for project_data in projects_data:
            project = Project(**project_data)
            db.add(project)
        
        db.commit()
        
        # 为每个项目创建示例里程碑
        projects = db.query(Project).all()
        for project in projects:
            milestones_data = [
                {
                    "project_id": project.id,
                    "name": f"{project.name} - 完成首次交互",
                    "description": "完成第一次跨链/交易操作",
                    "status": "pending",
                    "target_date": datetime.utcnow() + timedelta(days=7)
                },
                {
                    "project_id": project.id,
                    "name": f"{project.name} - 完成10次交易",
                    "description": "累计完成10次链上交易",
                    "status": "pending",
                    "target_date": datetime.utcnow() + timedelta(days=30)
                },
                {
                    "project_id": project.id,
                    "name": f"{project.name} - 达到1000美元TVL",
                    "description": "总锁定价值达到1000美元",
                    "status": "pending",
                    "target_date": datetime.utcnow() + timedelta(days=60)
                },
            ]
            
            for milestone_data in milestones_data:
                milestone = Milestone(**milestone_data)
                db.add(milestone)
        
        db.commit()
        print("示例数据初始化完成！")
        
    except Exception as e:
        print(f"初始化数据失败: {str(e)}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_sample_data()

