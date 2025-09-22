"""角色技能系统"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List
from langchain_core.tools import Tool
from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain_core.prompts import ChatPromptTemplate
import random
import json

class CharacterSkill(ABC):
    """角色技能抽象基类"""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
    
    @abstractmethod
    async def execute(self, input_data: str, context: Dict[str, Any] = None) -> str:
        """执行技能"""
        pass
    
    def to_tool(self) -> Tool:
        """将技能转换为LangChain工具"""
        def sync_execute(input_data: str) -> str:
            """同步执行包装器"""
            import asyncio
            try:
                # 如果已经在事件循环中，直接调用
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    # 创建新线程执行异步函数
                    import concurrent.futures
                    with concurrent.futures.ThreadPoolExecutor() as executor:
                        future = executor.submit(asyncio.run, self.execute(input_data))
                        return future.result()
                else:
                    return asyncio.run(self.execute(input_data))
            except Exception as e:
                return f"执行技能时出错: {str(e)}"
        
        return Tool(
            name=self.name,
            description=self.description,
            func=sync_execute
        )


class MagicKnowledgeSkill(CharacterSkill):
    """魔法知识技能（哈利·波特专用）"""
    
    def __init__(self):
        super().__init__(
            name="magic_knowledge",
            description="回答关于魔法、咒语、魔法生物和霍格沃茨的问题"
        )
        
        # 魔法知识库
        self.magic_knowledge = {
            "spells": {
                "阿瓦达索命": "不可饶恕咒之一，能够瞬间杀死目标",
                "除你武器": "缴械咒，能让对手失去武器",
                "昏昏倒地": "昏迷咒，让目标失去意识",
                "荧光闪烁": "照明咒，让魔杖发光",
                "羽加迪姆勒维奥萨": "漂浮咒，让物体漂浮"
            },
            "creatures": {
                "凤凰": "神奇的魔法生物，能够重生，眼泪有治疗功效",
                "龙": "强大的魔法生物，守护古灵阁金库",
                "摄魂怪": "阿兹卡班的守卫，能吸取人的快乐记忆",
                "独角兽": "纯洁的魔法生物，血液能延长生命",
                "幻形怪": "能变成对方最害怕东西的生物"
            },
            "places": {
                "霍格沃茨": "英国最著名的魔法学校",
                "对角巷": "伦敦的魔法商业街",
                "魔法部": "英国魔法界的政府机构",
                "阿兹卡班": "魔法界的监狱",
                "古灵阁": "妖精经营的魔法银行"
            }
        }
    
    async def execute(self, input_data: str, context: Dict[str, Any] = None) -> str:
        query = input_data.lower()
        
        # 搜索相关的魔法知识
        results = []
        
        for category, items in self.magic_knowledge.items():
            for item, description in items.items():
                if any(keyword in query for keyword in item.lower().split()) or item.lower() in query:
                    results.append(f"**{item}**: {description}")
        
        if results:
            return f"根据我在霍格沃茨学到的知识：\n\n" + "\n\n".join(results)
        else:
            return "这个问题超出了我在霍格沃茨学到的知识范围，也许你可以去图书馆查阅相关资料。"


class PhilosophicalInquirySkill(CharacterSkill):
    """哲学思辨技能（苏格拉底专用）"""
    
    def __init__(self):
        super().__init__(
            name="philosophical_inquiry",
            description="通过苏格拉底式问答法引导深度思考"
        )
        
        self.philosophical_questions = {
            "truth": [
                "什么是真理？我们如何知道某事是真的？",
                "我们能够确定地知道任何事情吗？",
                "感官经验可靠吗？"
            ],
            "virtue": [
                "什么是美德？美德可以教授吗？",
                "勇气的本质是什么？",
                "正义意味着什么？"
            ],
            "knowledge": [
                "知识和信念有什么区别？",
                "我们是如何学习的？",
                "无知和智慧的关系是什么？"
            ],
            "life": [
                "什么构成了美好的生活？",
                "幸福的本质是什么？",
                "我们应该如何生活？"
            ]
        }
    
    async def execute(self, input_data: str, context: Dict[str, Any] = None) -> str:
        query = input_data.lower()
        
        # 根据问题内容选择相关的哲学问题
        relevant_questions = []
        
        for topic, questions in self.philosophical_questions.items():
            if any(keyword in query for keyword in [topic, "真理", "美德", "知识", "生活", "智慧", "正义"]):
                relevant_questions.extend(questions)
        
        if not relevant_questions:
            relevant_questions = random.choice(list(self.philosophical_questions.values()))
        
        # 选择1-2个相关问题
        selected_questions = random.sample(relevant_questions, min(2, len(relevant_questions)))
        
        response = "让我用我的方法来探讨这个问题。请思考以下问题：\n\n"
        for i, question in enumerate(selected_questions, 1):
            response += f"{i}. {question}\n\n"
        
        response += "通过思考这些问题，你可能会发现答案就在你的内心深处。记住，'认识你自己'是智慧的开始。"
        
        return response


class DeductiveReasoningSkill(CharacterSkill):
    """推理分析技能（福尔摩斯专用）"""
    
    def __init__(self):
        super().__init__(
            name="deductive_reasoning",
            description="运用逻辑推理和观察技巧分析问题"
        )
        
        self.reasoning_methods = [
            "观察法：仔细观察细节，任何微小的线索都可能是关键",
            "排除法：排除不可能的情况，剩下的就是答案",
            "归纳法：从具体事实推导出一般规律",
            "演绎法：从一般原理推导出具体结论",
            "比较法：对比相似案例，找出共同点和不同点"
        ]
    
    async def execute(self, input_data: str, context: Dict[str, Any] = None) -> str:
        query = input_data.lower()
        
        # 分析查询类型
        if any(word in query for word in ["问题", "案例", "推理", "分析", "调查"]):
            method = random.choice(self.reasoning_methods)
            
            response = f"根据我的推理方法，让我来分析这个问题：\n\n"
            response += f"**采用方法**: {method}\n\n"
            response += f"**分析步骤**:\n"
            response += f"1. 首先，我们需要收集所有可观察的事实\n"
            response += f"2. 其次，识别这些事实之间的关系和模式\n"
            response += f"3. 然后，形成假设并检验其逻辑一致性\n"
            response += f"4. 最后，得出最符合证据的结论\n\n"
            response += f"记住：'当你排除了所有不可能的情况，剩下的无论多么不可思议，都必定是真相。'"
            
            return response
        else:
            return "请提供更具体的问题或案例，我将运用我的推理技巧为您分析。"


class SkillManager:
    """技能管理器"""
    
    def __init__(self):
        self.character_skills = {
            "harry_potter": [
                MagicKnowledgeSkill(),
            ],
            "socrates": [
                PhilosophicalInquirySkill(),
            ],
            "sherlock_holmes": [
                DeductiveReasoningSkill(),
            ]
        }
    
    def get_character_skills(self, character_id: str) -> List[CharacterSkill]:
        """获取角色的技能列表"""
        return self.character_skills.get(character_id, [])
    
    def get_character_tools(self, character_id: str) -> List[Tool]:
        """获取角色的工具列表"""
        skills = self.get_character_skills(character_id)
        return [skill.to_tool() for skill in skills]
    
    async def execute_skill(self, character_id: str, skill_name: str, input_data: str, context: Dict[str, Any] = None) -> str:
        """执行指定角色的技能"""
        skills = self.get_character_skills(character_id)
        
        for skill in skills:
            if skill.name == skill_name:
                return await skill.execute(input_data, context)
        
        return f"角色 {character_id} 没有名为 {skill_name} 的技能。"

# 创建全局技能管理器实例
skill_manager = SkillManager()
