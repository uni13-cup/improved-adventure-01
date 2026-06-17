from .. import db
from .models import User, HealthRecord, GAD7Assessment, FavoriteAction, Symptom, Action, SymptomAction

def init_db(app):
    """初始化数据库，创建所有表"""
    with app.app_context():
        db.create_all()
        print("数据库初始化完成，表结构已创建")
        
        # 初始化症状和动作数据
        init_symptoms_and_actions()

def init_symptoms_and_actions():
    """初始化症状和动作数据"""
    # 检查是否已有数据
    if Symptom.query.count() == 0:
        # 创建症状数据
        symptoms = [
            {"name": "腰痛", "description": "腰部疼痛，可能影响日常活动"},
            {"name": "颈痛", "description": "颈部疼痛，可能伴有僵硬感"},
            {"name": "肩痛", "description": "肩部疼痛，可能影响上肢活动"},
            {"name": "关节痛", "description": "关节部位疼痛，可能伴有肿胀"},
            {"name": "头痛", "description": "头部疼痛，可能影响日常生活"},
            {"name": "失眠", "description": "难以入睡或保持睡眠状态"},
            {"name": "焦虑", "description": "过度担忧或紧张的情绪状态"},
            {"name": "抑郁", "description": "持续的低落情绪，兴趣减退"}
        ]
        
        for symptom_data in symptoms:
            symptom = Symptom(
                symptom_name=symptom_data["name"],
                description=symptom_data["description"]
            )
            db.session.add(symptom)
        
        db.session.commit()
        print("症状数据初始化完成")
    
    if Action.query.count() == 0:
        # 创建动作数据
        actions = [
            {
                "name": "太极起势",
                "description": "太极的基本起势动作，有助于调整呼吸和体态",
                "benefit": "改善体态，调整呼吸，放松身心",
                "difficulty": "初级"
            },
            {
                "name": "左右野马分鬃",
                "description": "太极的经典动作，有助于改善平衡和协调性",
                "benefit": "改善平衡，增强协调性，缓解肩颈紧张",
                "difficulty": "初级"
            },
            {
                "name": "白鹤亮翅",
                "description": "太极的标志性动作，有助于拉伸和放松身体",
                "benefit": "拉伸身体，放松身心，改善体态",
                "difficulty": "初级"
            },
            {
                "name": "搂膝拗步",
                "description": "太极的基础动作，有助于改善下肢力量和平衡",
                "benefit": "增强下肢力量，改善平衡，缓解腰部紧张",
                "difficulty": "中级"
            },
            {
                "name": "手挥琵琶",
                "description": "太极的优雅动作，有助于改善上肢灵活性",
                "benefit": "改善上肢灵活性，放松肩部，调整呼吸",
                "difficulty": "中级"
            },
            {
                "name": "倒卷肱",
                "description": "太极的退步动作，有助于改善平衡和协调性",
                "benefit": "改善平衡，增强协调性，缓解腰部紧张",
                "difficulty": "中级"
            },
            {
                "name": "揽雀尾",
                "description": "太极的核心动作，包含掤、捋、挤、按四种技法",
                "benefit": "全面锻炼身体，改善协调性，增强力量",
                "difficulty": "高级"
            },
            {
                "name": "云手",
                "description": "太极的圆形动作，有助于改善协调性和灵活性",
                "benefit": "改善协调性，增强灵活性，放松身心",
                "difficulty": "高级"
            }
        ]
        
        for action_data in actions:
            action = Action(
                action_name=action_data["name"],
                description=action_data["description"],
                benefit=action_data["benefit"],
                difficulty=action_data["difficulty"]
            )
            db.session.add(action)
        
        db.session.commit()
        print("动作数据初始化完成")
    
    # 创建症状和动作的关联
    if SymptomAction.query.count() == 0:
        # 获取所有症状和动作
        symptoms = Symptom.query.all()
        actions = Action.query.all()
        
        # 创建关联
        # 腰痛 -> 太极起势, 搂膝拗步, 云手
        if symptoms and actions:
            symptom_action_pairs = [
                ("腰痛", ["太极起势", "搂膝拗步", "云手"]),
                ("颈痛", ["太极起势", "左右野马分鬃", "手挥琵琶"]),
                ("肩痛", ["太极起势", "左右野马分鬃", "手挥琵琶"]),
                ("关节痛", ["太极起势", "白鹤亮翅", "云手"]),
                ("头痛", ["太极起势", "白鹤亮翅", "手挥琵琶"]),
                ("失眠", ["太极起势", "白鹤亮翅", "倒卷肱"]),
                ("焦虑", ["太极起势", "白鹤亮翅", "倒卷肱"]),
                ("抑郁", ["太极起势", "白鹤亮翅", "倒卷肱"])
            ]
            
            for symptom_name, action_names in symptom_action_pairs:
                symptom = Symptom.query.filter_by(symptom_name=symptom_name).first()
                if symptom:
                    for action_name in action_names:
                        action = Action.query.filter_by(action_name=action_name).first()
                        if action:
                            symptom_action = SymptomAction(
                                symptom_id=symptom.symptom_id,
                                action_id=action.action_id
                            )
                            db.session.add(symptom_action)
            
            db.session.commit()
            print("症状和动作关联初始化完成")