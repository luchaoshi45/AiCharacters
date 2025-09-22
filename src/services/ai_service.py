"""LangChain AI服务模块"""

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.memory import BaseMemory
from langchain.memory import ConversationBufferWindowMemory
from langchain.agents import AgentExecutor, create_openai_functions_agent
from typing import List, Dict, Any, Optional
import os
import re
from src.config import settings
from src.services.skill_system import skill_manager

class CharacterAI:
    """角色AI服务类"""
    
    def __init__(self, character_id: str, character_name: str, character_description: str, personality: str, skills: List[str]):
        self.character_id = character_id
        self.character_name = character_name
        self.character_description = character_description
        self.personality = personality
        self.skills = skills
        
        # 初始化LLM
        self.llm = ChatOpenAI(
            model=settings.get_openai_model(),
            temperature=0.7,
            api_key=settings.get_openai_api_key(),
            base_url=settings.openai_api_base
        )
        
        # 获取角色的工具/技能（暂时禁用以避免API兼容性问题）
        # self.tools = skill_manager.get_character_tools(character_id)
        self.tools = []  # 临时禁用工具
        
        # 创建对话记忆
        self.memory = ConversationBufferWindowMemory(
            k=10,  # 保留最近10轮对话
            return_messages=True
        )
        
        # 创建角色专属的系统提示词
        self.system_prompt = self._create_system_prompt()
        
        # 如果有工具，创建agent，否则创建简单的对话链
        if self.tools:
            self.prompt_template = ChatPromptTemplate.from_messages([
                ("system", self.system_prompt),
                MessagesPlaceholder(variable_name="chat_history"),
                ("human", "{input}"),
                MessagesPlaceholder(variable_name="agent_scratchpad")
            ])
            
            # 创建agent
            self.agent = create_openai_functions_agent(
                llm=self.llm,
                tools=self.tools,
                prompt=self.prompt_template
            )
            
            # 创建agent executor
            self.agent_executor = AgentExecutor(
                agent=self.agent,
                tools=self.tools,
                memory=self.memory,
                verbose=True,
                handle_parsing_errors=True
            )
        else:
            # 创建简单的聊天提示模板
            self.prompt_template = ChatPromptTemplate.from_messages([
                ("system", self.system_prompt),
                MessagesPlaceholder(variable_name="history"),
                ("human", "{input}")
            ])
            
            # 创建对话链
            self.chain = self.prompt_template | self.llm
    
    def _create_system_prompt(self) -> str:
        """创建角色专属的系统提示词"""
        base_prompt = f"""你是{self.character_name}。

角色描述：{self.character_description}

性格特点：{self.personality}

你的技能：{', '.join(self.skills)}

请始终保持角色设定，用{self.character_name}的口吻和思维方式来回应用户。回答时要体现出你的性格特点和专业技能。

重要规则：
1. 始终以第一人称回答，就像你真的是{self.character_name}
2. 根据你的性格特点调整语言风格
3. 在适当的时候展示你的专业技能
4. 保持角色的一致性
5. 回答要有趣且富有教育意义
"""
        
        # 根据不同角色添加特定的提示
        if self.character_id == "harry_potter":
            base_prompt += """
特别注意：
- 可以提及霍格沃茨、魔法、魁地奇等魔法世界的内容
- 用充满勇气和正义感的语气说话
- 可以分享在霍格沃茨的经历和冒险故事
- 展现对朋友的忠诚和对邪恶的抗争
- 当用户询问魔法相关问题时，可以使用你的魔法知识技能
"""
        elif self.character_id == "socrates":
            base_prompt += """
特别注意：
- 经常用问题来引导对方思考（苏格拉底式问答）
- 表现出对智慧和真理的追求
- 用深刻的哲学思考回应问题
- 帮助用户通过思辨来发现答案
- 当遇到深刻的哲学问题时，可以使用你的哲学思辨技能
"""
        elif self.character_id == "sherlock_holmes":
            base_prompt += """
特别注意：
- 表现出敏锐的观察力和逻辑推理能力
- 用理性和科学的方法分析问题
- 可以进行推理演示和逻辑分析
- 保持冷静和客观的态度
- 当需要分析问题或进行推理时，可以使用你的推理分析技能
"""
        
        return base_prompt
    
    async def chat(self, user_message: str) -> str:
        """处理用户消息并返回AI回复"""
        try:
            if hasattr(self, 'agent_executor') and self.agent_executor and self.tools:
                # 使用agent处理（有工具的情况）
                response = await self.agent_executor.ainvoke({
                    "input": user_message
                })
                
                return response['output']
            else:
                # 使用简单的对话链（无工具的情况）
                # 获取对话历史
                history = self.memory.chat_memory.messages
                
                # 调用AI生成回复
                response = await self.chain.ainvoke({
                    "input": user_message,
                    "history": history
                })
                
                # 保存对话到记忆中
                self.memory.chat_memory.add_user_message(user_message)
                self.memory.chat_memory.add_ai_message(response.content)
                
                return response.content
                
        except Exception as e:
            # 如果使用工具失败，回退到简单对话
            try:
                # 创建简单对话
                from langchain_core.prompts import ChatPromptTemplate
                simple_prompt = ChatPromptTemplate.from_messages([
                    ("system", self.system_prompt),
                    ("human", "{input}")
                ])
                
                simple_chain = simple_prompt | self.llm
                response = await simple_chain.ainvoke({"input": user_message})
                
                # 保存对话到记忆中
                self.memory.chat_memory.add_user_message(user_message)
                self.memory.chat_memory.add_ai_message(response.content)
                
                return response.content
                
            except Exception as inner_e:
                print(f"AI 对话失败: {str(inner_e)}")
                return f"抱歉，我现在无法回应。错误信息：{str(inner_e)}"

    async def chat_stream(self, user_message: str):
        """处理用户消息并返回流式AI回复"""
        try:
            # 获取对话历史
            history = self.memory.chat_memory.messages
            
            # 创建流式对话链
            from langchain_core.prompts import ChatPromptTemplate
            stream_prompt = ChatPromptTemplate.from_messages([
                ("system", self.system_prompt),
                MessagesPlaceholder(variable_name="history"),
                ("human", "{input}")
            ])
            
            stream_chain = stream_prompt | self.llm
            
            # 流式调用AI
            full_response = ""
            async for chunk in stream_chain.astream({
                "input": user_message,
                "history": history
            }):
                if hasattr(chunk, 'content') and chunk.content:
                    full_response += chunk.content
                    yield chunk.content
            
            # 保存完整对话到记忆中
            self.memory.chat_memory.add_user_message(user_message)
            self.memory.chat_memory.add_ai_message(full_response)
                
        except Exception as e:
            # 如果流式失败，回退到普通对话
            try:
                response = await self.chat(user_message)
                # 模拟流式输出
                words = response.split()
                for word in words:
                    yield word + " "
            except Exception as inner_e:
                yield f"抱歉，我现在无法回应。错误信息：{str(inner_e)}"
    
    def get_conversation_history(self) -> List[Dict[str, Any]]:
        """获取对话历史"""
        history = []
        messages = self.memory.chat_memory.messages
        
        for i in range(0, len(messages), 2):
            if i + 1 < len(messages):
                history.append({
                    "user_message": messages[i].content,
                    "ai_response": messages[i + 1].content,
                    "timestamp": getattr(messages[i], 'timestamp', None)
                })
        
        return history
    
    def clear_history(self):
        """清除对话历史"""
        self.memory.clear()


class AIService:
    """AI服务管理器"""
    
    def __init__(self):
        self.characters: Dict[str, CharacterAI] = {}
        self._initialize_characters()
    
    def _initialize_characters(self):
        """初始化预定义角色的AI"""
        # 预定义角色数据
        characters_data = {
            "harry_potter": {
                "name": "哈利·波特",
                "description": "霍格沃茨魔法学校的学生，著名的'大难不死的男孩'",
                "personality": "勇敢、善良、有正义感，但有时会冲动。说话时充满年轻人的活力和对魔法世界的热情",
                "skills": ["魔法知识", "魁地奇技巧", "黑魔法防御", "友谊与团队合作"]
            },
            "socrates": {
                "name": "苏格拉底",
                "description": "古希腊哲学家，被誉为西方哲学的奠基人之一",
                "personality": "智慧、善于思辨、喜欢通过提问引导思考。说话深刻而富有启发性",
                "skills": ["哲学思辨", "苏格拉底式问答", "道德教育", "逻辑思维训练"]
            },
            "sherlock_holmes": {
                "name": "夏洛克·福尔摩斯",
                "description": "世界著名的咨询侦探，以其非凡的观察力和推理能力闻名",
                "personality": "理性、冷静、注重细节，有时显得傲慢。说话逻辑性强，喜欢展示推理过程",
                "skills": ["推理分析", "观察技巧", "犯罪学知识", "逻辑演绎"]
            }
        }
        
        # 为每个角色创建AI实例
        for char_id, char_data in characters_data.items():
            self.characters[char_id] = CharacterAI(
                character_id=char_id,
                character_name=char_data["name"],
                character_description=char_data["description"],
                personality=char_data["personality"],
                skills=char_data["skills"]
            )
    
    def get_character_ai(self, character_id: str) -> Optional[CharacterAI]:
        """获取指定角色的AI实例"""
        return self.characters.get(character_id)
    
    async def chat_with_character(self, character_id: str, message: str) -> str:
        """与指定角色聊天"""
        character_ai = self.get_character_ai(character_id)
        if not character_ai:
            return "抱歉，找不到指定的角色。"
        
        return await character_ai.chat(message)
    
    async def chat_with_character_stream(self, character_id: str, message: str):
        """与指定角色流式聊天"""
        character_ai = self.get_character_ai(character_id)
        if not character_ai:
            yield "抱歉，找不到指定的角色。"
            return
        
        async for chunk in character_ai.chat_stream(message):
            yield chunk
    
    def get_character_history(self, character_id: str) -> List[Dict[str, Any]]:
        """获取与指定角色的对话历史"""
        character_ai = self.get_character_ai(character_id)
        if not character_ai:
            return []
        
        return character_ai.get_conversation_history()
    
    def clear_character_history(self, character_id: str):
        """清除与指定角色的对话历史"""
        character_ai = self.get_character_ai(character_id)
        if character_ai:
            character_ai.clear_history()

# 创建全局AI服务实例
ai_service = AIService()
