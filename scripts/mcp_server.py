import os
import json
import sys
import warnings
warnings.filterwarnings("ignore")
from typing import Optional, List, Dict
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP Server
mcp = FastMCP("funfun-edu-gems")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG_PATH = os.path.join(BASE_DIR, 'references', 'gems_registry.json')
CAT_PATH = os.path.join(BASE_DIR, 'references', 'categories.json')
ENHANCED_PATH = os.path.join(BASE_DIR, 'references', 'gems_enhanced_metadata.json')

def load_data():
    with open(REG_PATH, 'r', encoding='utf-8') as f:
        gems = json.load(f)
    with open(CAT_PATH, 'r', encoding='utf-8') as f:
        categories = json.load(f)
    enhanced = {}
    if os.path.exists(ENHANCED_PATH):
        with open(ENHANCED_PATH, 'r', encoding='utf-8') as f:
            for item in json.load(f):
                enhanced[item['id']] = item
    return gems, categories, enhanced

@mcp.tool()
def search_edu_gems(keyword: str = "", category: str = "") -> str:
    """
    Search across all 172 educational Gemini Gems by keyword (name, description, or instructions) or category.
    
    Categories:
    - special_education: 特殊教育與個別化支持 (24 gems)
    - lesson_planning: 教學設計與素養教案 (20 gems)
    - assessment_and_grading: 評量、命題與作業批改 (27 gems)
    - language_and_reading: 語文學習與閱讀引導 (45 gems)
    - classroom_management: 班級經營與親師溝通 (7 gems)
    - visual_and_design: 視覺設計與教育繪圖 (35 gems)
    - gamification: 遊戲化學習與教具 (4 gems)
    - school_admin: 行政公文與專案計畫 (10 gems)
    """
    gems, categories, enhanced = load_data()
    results = []
    
    # Filter by category if given
    cat_gem_ids = set()
    if category:
        if category in categories:
            cat_gem_ids = {g['id'] for g in categories[category]['gems']}
        else:
            return f"無效分類。可用分類包括: {', '.join(categories.keys())}"

    keyword_clean = keyword.strip().lower()
    for g in gems:
        if category and g['id'] not in cat_gem_ids:
            continue
        
        if keyword_clean:
            match_name = keyword_clean in g['name'].lower()
            match_desc = keyword_clean in g.get('description', '').lower()
            match_inst = keyword_clean in g.get('instructions', '').lower()
            enh = enhanced.get(g['id'], {})
            match_enh = keyword_clean in enh.get('scenario', '').lower()
            
            if not (match_name or match_desc or match_inst or match_enh):
                continue
                
        enh = enhanced.get(g['id'], {})
        results.append({
            "id": g['id'],
            "name": g['name'],
            "category": enh.get('category_name', '教育工具'),
            "scenario": enh.get('scenario', g.get('description', '')[:60]),
            "example_prompt": enh.get('example', '')[:100]
        })
        
    if not results:
        return f"找不到符合關鍵字「{keyword}」的 Gem。請嘗試更精簡的詞彙（如：作文、特教、公文、心智圖、命題）。"
        
    output = [f"找到 {len(results)} 款符合條件的教育 Gems：\n"]
    for idx, r in enumerate(results, 1):
        output.append(f"{idx}. 【{r['name']}】(ID: {r['id']})")
        output.append(f"   領域：{r['category']}")
        output.append(f"   適用情境：{r['scenario']}")
        if r['example_prompt']:
            output.append(f"   提問範例：{r['example_prompt']}")
        output.append("")
    return "\n".join(output)

@mcp.tool()
def get_gem_details(gem_name_or_id: str) -> str:
    """
    Retrieve the full system instructions, persona, and guidelines for a specific Gem by its Name or ID.
    The AI Agent should adopt this persona and instruction set to execute the user's educational task.
    """
    gems, categories, enhanced = load_data()
    target = gem_name_or_id.strip().lower()
    
    match = None
    # 1. Exact ID match
    for g in gems:
        if g['id'].lower() == target:
            match = g
            break
            
    # 2. Exact or substring name match
    if not match:
        for g in gems:
            if target in g['name'].lower() or g['name'].lower() in target:
                match = g
                break
                
    if not match:
        return f"找不到名稱或 ID 包含「{gem_name_or_id}」的 Gem。請先使用 search_edu_gems 搜尋正確名稱。"
        
    enh = enhanced.get(match['id'], {})
    gem_url = match.get('url') or f"https://gemini.google.com/gem/{match['id']}"
    category_name = enh.get('category_name', '教育')
    scenario = enh.get('scenario', match.get('description', ''))
    guidance = enh.get('guidance', '')
    example = enh.get('example', '')
    instructions = match.get('instructions', '（無額外指令）')
    
    res = [
        "==================================================",
        f"Gem 名稱：{match['name']}",
        f"Gem ID：{match['id']}",
        f"所屬領域：{category_name}",
        f"官方連結：{gem_url}",
        "--------------------------------------------------",
        f"【建議使用情境】：\n{scenario}",
        f"\n【步驟引導】：\n{guidance}",
        f"\n【實戰 Prompt 範例】：\n{example}",
        "--------------------------------------------------",
        "【完整系統指令 / System Instructions】（請 Agent 遵循此角色與規範執行）：",
        instructions,
        "=================================================="
    ]
    return "\n".join(res)

@mcp.tool()
def list_all_categories() -> str:
    """
    List the 8 educational categories in FunFun Edu Gem Hub and the count of gems in each.
    """
    gems, categories, _ = load_data()
    output = ["🎓 FunFun Edu Gem Hub 八大領域分類清單：\n"]
    for cat_id, info in categories.items():
        output.append(f"• 【{cat_id}】{info['title']}（共 {len(info['gems'])} 款）")
        output.append(f"  說明：{info['description']}\n")
    return "\n".join(output)

if __name__ == "__main__":
    mcp.run()
