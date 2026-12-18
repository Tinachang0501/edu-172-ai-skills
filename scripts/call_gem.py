#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FunFun Edu Gem Hub - Universal AI Agent Dispatcher CLI
Allows any AI agent (Claude Code, Cursor, Windsurf, Antigravity, Terminal, Python) to query, retrieve, and invoke any of the 172 Gems.
"""

import os
import sys
import json
import argparse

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

def search_gems(keyword="", category_id=None, limit=10):
    gems, categories, enhanced = load_data()
    kw = keyword.strip().lower()
    results = []
    
    for g in gems:
        enh = enhanced.get(g['id'], {})
        cat_id = enh.get('category_id', '')
        if category_id and cat_id.lower() != category_id.strip().lower():
            continue
            
        full_text = f"{g['name']} {g.get('description','')} {g.get('instructions','')} {enh.get('scenario','')} {enh.get('example','')}".lower()
        if not kw or kw in full_text:
            results.append({
                "id": g['id'],
                "name": g['name'],
                "category": enh.get('category_name', '教育工具'),
                "scenario": enh.get('scenario', g.get('description', '')[:70]),
                "guidance": enh.get('guidance', ''),
                "example": enh.get('example', '')
            })
            if len(results) >= limit:
                break
    return results

def get_gem(target_str):
    gems, categories, enhanced = load_data()
    target = target_str.strip().lower()
    
    match = None
    for g in gems:
        if g['id'].lower() == target:
            match = g
            break
    if not match:
        for g in gems:
            if target in g['name'].lower() or g['name'].lower() in target:
                match = g
                break
                
    if not match:
        return None
        
    enh = enhanced.get(match['id'], {})
    return {
        "id": match['id'],
        "name": match['name'],
        "category": enh.get('category_name', '教育工具'),
        "url": match.get('url') or f"https://gemini.google.com/gem/{match['id']}",
        "scenario": enh.get('scenario', match.get('description', '')),
        "guidance": enh.get('guidance', ''),
        "example": enh.get('example', ''),
        "instructions": match.get('instructions', '')
    }

def main():
    parser = argparse.ArgumentParser(description="FunFun Edu Gem Hub AI Agent Dispatcher")
    subparsers = parser.add_subparsers(dest="command", help="Subcommand to execute")
    
    # search
    search_parser = subparsers.add_parser("search", help="Search gems by keyword")
    search_parser.add_argument("keyword", nargs="?", default="", help="Keyword to search")
    search_parser.add_argument("-c", "--category", help="Category filter")
    search_parser.add_argument("-n", "--limit", type=int, default=10, help="Max results")
    search_parser.add_argument("--json", action="store_true", help="Output as JSON")
    
    # get
    get_parser = subparsers.add_parser("get", help="Get full Gem system prompt and guidance")
    get_parser.add_argument("name_or_id", help="Gem Name or ID")
    get_parser.add_argument("--json", action="store_true", help="Output as JSON")
    
    # list
    list_parser = subparsers.add_parser("list", help="List all 8 categories")
    list_parser.add_argument("--json", action="store_true", help="Output as JSON")
    
    args = parser.parse_args()
    
    if args.command == "search":
        res = search_gems(args.keyword, args.category, args.limit)
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(f"找到 {len(res)} 款相關 Gems：\n")
            for idx, r in enumerate(res, 1):
                print(f"{idx}. 【{r['name']}】 (ID: {r['id']})")
                print(f"   領域：{r['category']}")
                print(f"   情境：{r['scenario']}")
                print(f"   範例：{r['example'][:80]}...\n")
                
    elif args.command == "get":
        gem = get_gem(args.name_or_id)
        if not gem:
            print(f"找不到「{args.name_or_id}」相關的 Gem。請使用 search 先行檢索。")
            sys.exit(1)
        if args.json:
            print(json.dumps(gem, ensure_ascii=False, indent=2))
        else:
            print("=" * 60)
            print(f"Gem: {gem['name']} (ID: {gem['id']})")
            print(f"領域: {gem['category']}")
            print(f"連結: {gem['url']}")
            print("-" * 60)
            print("【建議情境】:\n" + gem['scenario'])
            print("\n【引導說明】:\n" + gem['guidance'])
            print("\n【實戰範例】:\n" + gem['example'])
            print("-" * 60)
            print("【System Instructions / 提示詞】:\n" + gem['instructions'])
            print("=" * 60)
            
    elif args.command == "list":
        gems, categories, _ = load_data()
        if args.json:
            print(json.dumps(categories, ensure_ascii=False, indent=2))
        else:
            print("🎓 FunFun Edu Gem Hub 8 大核心教學領域：\n")
            for cat_id, c in categories.items():
                print(f"• [{cat_id}] {c['title']} ({len(c['gems'])} 款)")
                print(f"  {c['description']}\n")
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
