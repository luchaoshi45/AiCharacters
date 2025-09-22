"""角色相关API路由"""

from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from pydantic import BaseModel
from src.services.skill_system import skill_manager

router = APIRouter()

class Character(BaseModel):
    """角色模型"""
    id: str
    name: str
    description: str
    personality: str
    avatar_url: str = ""
    skills: List[str] = []

# 预定义的角色数据
CHARACTERS = {
    "harry_potter": Character(
        id="harry_potter",
        name="哈利·波特",
        description="霍格沃茨魔法学校的学生，著名的'大难不死的男孩'",
        personality="勇敢、善良、有正义感，但有时会冲动",
        skills=["魔法知识", "魁地奇技巧", "黑魔法防御"]
    ),
    "socrates": Character(
        id="socrates",
        name="苏格拉底",
        description="古希腊哲学家，被誉为西方哲学的奠基人之一",
        personality="智慧、善于思辨、喜欢通过提问引导思考",
        skills=["哲学思辨", "苏格拉底式问答", "道德教育"]
    ),
    "sherlock_holmes": Character(
        id="sherlock_holmes",
        name="夏洛克·福尔摩斯",
        description="世界著名的咨询侦探，以其非凡的观察力和推理能力闻名",
        personality="理性、冷静、注重细节，有时显得傲慢",
        skills=["推理分析", "观察技巧", "犯罪学知识"]
    )
}

@router.get("/", response_model=List[Character])
async def get_all_characters():
    """获取所有可用角色"""
    return list(CHARACTERS.values())

@router.get("/{character_id}", response_model=Character)
async def get_character(character_id: str):
    """根据ID获取特定角色"""
    if character_id not in CHARACTERS:
        raise HTTPException(status_code=404, detail="角色未找到")
    return CHARACTERS[character_id]

@router.get("/search/{query}")
async def search_characters(query: str):
    """搜索角色"""
    results = []
    query_lower = query.lower()
    
    for character in CHARACTERS.values():
        if (query_lower in character.name.lower() or 
            query_lower in character.description.lower()):
            results.append(character)
    
    return results

@router.get("/{character_id}/skills")
async def get_character_skills(character_id: str):
    """获取角色的技能详情"""
    if character_id not in CHARACTERS:
        raise HTTPException(status_code=404, detail="角色未找到")
    
    skills = skill_manager.get_character_skills(character_id)
    skill_details = []
    
    for skill in skills:
        skill_details.append({
            "name": skill.name,
            "description": skill.description,
            "display_name": {
                "magic_knowledge": "魔法知识",
                "philosophical_inquiry": "哲学思辨", 
                "deductive_reasoning": "推理分析"
            }.get(skill.name, skill.name)
        })
    
    return {
        "character_id": character_id,
        "character_name": CHARACTERS[character_id].name,
        "skills": skill_details
    }
