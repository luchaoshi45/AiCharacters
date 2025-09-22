"""角色技能系统 - 精简版"""

from typing import Dict, List
import random

class SkillManager:
    """技能管理器"""
    
    def __init__(self):
        self.skills = {
            "harry_potter": {
                "name": "magic_knowledge",
                "description": "回答关于魔法、咒语、魔法生物和霍格沃茨的问题"
            },
            "socrates": {
                "name": "philosophical_inquiry", 
                "description": "通过苏格拉底式问答法引导深度思考"
            },
            "sherlock_holmes": {
                "name": "deductive_reasoning",
                "description": "运用逻辑推理和观察技巧分析问题"
            }
        }
        
        # 简化的知识库
        self.knowledge = {
            "harry_potter": {
                "阿瓦达索命": "不可饶恕咒之一，能够瞬间杀死目标",
                "除你武器": "缴械咒，能让对手失去武器", 
                "霍格沃茨": "英国最著名的魔法学校",
                "摄魂怪": "阿兹卡班的守卫，能吸取人的快乐记忆"
            },
            "socrates": [
                "什么是真理？我们如何知道某事是真的？",
                "什么是美德？美德可以教授吗？",
                "什么构成了美好的生活？",
                "我们应该如何生活？"
            ],
            "sherlock_holmes": [
                "观察法：仔细观察细节，任何微小的线索都可能是关键",
                "排除法：排除不可能的情况，剩下的就是答案", 
                "演绎法：从一般原理推导出具体结论"
            ]
        }
    
    def get_character_skills(self, character_id: str) -> List[Dict]:
        """获取角色技能"""
        skill = self.skills.get(character_id)
        return [skill] if skill else []
    
    async def execute_skill(self, character_id: str, skill_name: str, input_data: str) -> str:
        """执行技能"""
        if character_id == "harry_potter":
            return self._magic_skill(input_data)
        elif character_id == "socrates":
            return self._philosophy_skill(input_data)
        elif character_id == "sherlock_holmes":
            return self._reasoning_skill(input_data)
        else:
            return "未知角色技能"
    
    def _magic_skill(self, query: str) -> str:
        """魔法技能"""
        query_lower = query.lower()
        knowledge = self.knowledge["harry_potter"]
        
        for item, desc in knowledge.items():
            if item.lower() in query_lower:
                return f"根据我在霍格沃茨学到的知识：**{item}**: {desc}"
        
        return "这个问题超出了我在霍格沃茨学到的知识范围。"
    
    def _philosophy_skill(self, query: str) -> str:
        """哲学技能"""
        questions = random.sample(self.knowledge["socrates"], 2)
        response = "让我用我的方法来探讨这个问题。请思考：\n\n"
        for i, q in enumerate(questions, 1):
            response += f"{i}. {q}\n\n"
        response += "记住，'认识你自己'是智慧的开始。"
        return response
    
    def _reasoning_skill(self, query: str) -> str:
        """推理技能"""
        method = random.choice(self.knowledge["sherlock_holmes"])
        return f"根据我的推理方法：\n\n**采用方法**: {method}\n\n当你排除了所有不可能的情况，剩下的无论多么不可思议，都必定是真相。"

# 全局实例
skill_manager = SkillManager()
