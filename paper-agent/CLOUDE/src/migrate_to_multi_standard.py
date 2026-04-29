"""
数据迁移脚本：将旧版单标准数据转换为新的多标准格式
无需重新通过LLM生成，直接转换现有数据并添加必要的元数据
"""

import argparse
import json
import logging
import shutil
from pathlib import Path
from typing import Dict, Any, List, Optional
import re

import yaml
from neo4j import GraphDatabase


def read_config(path: str) -> Dict[str, Any]:
    with open(path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def detect_language_from_text(text: str) -> str:
    """基于文本内容检测语言"""
    if not text:
        return "zh"
    
    chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
    english_chars = len(re.findall(r'[a-zA-Z]', text))
    total_chars = max(chinese_chars + english_chars, 1)
    
    chinese_ratio = chinese_chars / total_chars
    if chinese_ratio > 0.3:
        return "zh"
    else:
        return "en"


def detect_standard_from_filename(filename: str) -> str:
    """从文件名检测标准体系"""
    filename = filename.upper()
    
    # 检测各种标准模式
    if re.search(r'\bGB[T]?\s*\d+', filename) or '国标' in filename or '中国' in filename:
        return "GB"
    elif re.search(r'\bEN\s*\d+', filename) or 'EUROPEAN' in filename:
        return "EN"
    elif re.search(r'\b(ASTM|SAE|ANSI)\s*[A-Z]?\d+', filename) or 'AMERICAN' in filename or 'US' in filename:
        return "US"
    else:
        # 默认为GB（假设大部分现有数据为国标）
        return "GB"


def migrate_chunk_file(source_path: Path, target_dir: Path, standard: str, 
                      standards_cfg: Dict[str, Any]) -> List[Dict[str, Any]]:
    """迁移单个chunk文件"""
    
    standard_cfg = standards_cfg.get(standard, {})
    default_language = standard_cfg.get('language', 'zh')
    
    chunks = []
    
    print(f"处理chunk文件: {source_path} -> 标准: {standard}")
    
    with source_path.open('r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            if not line.strip():
                continue
            
            try:
                data = json.loads(line)
                
                # 跳过非chunk记录
                if data.get('type') != 'chunk':
                    continue
                
                # 检测语言（优先从文本内容检测，其次使用配置默认值）
                text_content = data.get('text', '')
                detected_language = detect_language_from_text(text_content)
                
                # 添加新的元数据
                data['standard'] = standard
                data['language'] = detected_language
                data['source_file'] = source_path.name
                
                # 确保必要字段存在
                if 'chunk_type' not in data:
                    data['chunk_type'] = 'section'
                
                chunks.append(data)
                
            except json.JSONDecodeError as e:
                logging.warning(f"跳过无效JSON行 {source_path}:{line_num}: {e}")
    
    # 写入目标文件
    target_file = target_dir / source_path.name
    
    # 确保目标目录存在（处理Windows文件系统问题）
    try:
        target_dir.mkdir(parents=True, exist_ok=True)
    except FileExistsError:
        # 如果目录创建失败，可能是存在同名文件，先删除再创建
        if target_dir.exists() and target_dir.is_file():
            print(f"  警告: 发现同名文件 {target_dir}，正在删除...")
            target_dir.unlink()
            target_dir.mkdir(parents=True, exist_ok=True)
        else:
            raise
    
    with target_file.open('w', encoding='utf-8') as f:
        for chunk in chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + '\n')
    
    print(f"  迁移完成: {len(chunks)} 个chunks -> {target_file}")
    return chunks


def migrate_rel_file(source_path: Path, target_dir: Path, standard: str) -> List[Dict[str, Any]]:
    """迁移单个relation文件"""
    
    relations = []
    
    print(f"处理relation文件: {source_path} -> 标准: {standard}")
    
    with source_path.open('r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            if not line.strip():
                continue
            
            try:
                data = json.loads(line)
                
                # 跳过非relation记录
                if data.get('type') != 'relation':
                    continue
                
                # 添加标准体系元数据
                data['standard'] = standard
                
                # 确保关系类型字段存在
                if 'type' not in data and 'relation_type' not in data:
                    data['type'] = 'references'
                
                relations.append(data)
                
            except json.JSONDecodeError as e:
                logging.warning(f"跳过无效JSON行 {source_path}:{line_num}: {e}")
    
    # 写入目标文件
    target_file = target_dir / source_path.name
    
    # 确保目标目录存在（处理Windows文件系统问题）
    try:
        target_dir.mkdir(parents=True, exist_ok=True)
    except FileExistsError:
        # 如果目录创建失败，可能是存在同名文件，先删除再创建
        if target_dir.exists() and target_dir.is_file():
            print(f"  警告: 发现同名文件 {target_dir}，正在删除...")
            target_dir.unlink()
            target_dir.mkdir(parents=True, exist_ok=True)
        else:
            raise
    
    with target_file.open('w', encoding='utf-8') as f:
        for rel in relations:
            f.write(json.dumps(rel, ensure_ascii=False) + '\n')
    
    print(f"  迁移完成: {len(relations)} 个relations -> {target_file}")
    return relations


def backup_existing_data(chunk_dir: Path, rel_dir: Path, backup_dir: Path):
    """备份现有数据"""
    print(f"备份现有数据到: {backup_dir}")
    
    backup_dir.mkdir(parents=True, exist_ok=True)
    
    # 备份chunks
    if chunk_dir.exists():
        backup_chunk_dir = backup_dir / "chunks_backup"
        shutil.copytree(chunk_dir, backup_chunk_dir, dirs_exist_ok=True)
        print(f"  chunks备份完成: {backup_chunk_dir}")
    
    # 备份relations
    if rel_dir.exists():
        backup_rel_dir = backup_dir / "rels_backup"
        shutil.copytree(rel_dir, backup_rel_dir, dirs_exist_ok=True)
        print(f"  relations备份完成: {backup_rel_dir}")


def update_neo4j_data(cfg: Dict[str, Any], migrated_data: Dict[str, Any]):
    """更新Neo4j中的数据，添加新的元数据字段"""
    
    neo_cfg = cfg['neo4j']
    driver = GraphDatabase.driver(
        neo_cfg['uri'], 
        auth=(neo_cfg['user'], neo_cfg['password'])
    )
    
    database = neo_cfg.get('database')
    
    print("更新Neo4j数据库中的节点元数据...")
    
    try:
        with driver.session(database=database) if database else driver.session() as session:
            
            # 统计信息
            total_updated_chunks = 0
            total_updated_relations = 0
            
            # 更新chunks
            for standard, chunks in migrated_data.get('chunks', {}).items():
                print(f"  更新 {standard} 标准的chunks...")
                
                for chunk in chunks:
                    chunk_id = chunk.get('id')
                    if not chunk_id:
                        continue
                    
                    # 更新chunk节点的元数据
                    result = session.run("""
                        MATCH (c:Chunk {id: $id})
                        SET c.standard = $standard,
                            c.language = $language,
                            c.source_file = $source_file
                        RETURN c.id as updated_id
                    """, 
                    id=chunk_id,
                    standard=chunk.get('standard'),
                    language=chunk.get('language'),
                    source_file=chunk.get('source_file')
                    )
                    
                    if result.single():
                        total_updated_chunks += 1
            
            # 更新relations
            for standard, relations in migrated_data.get('relations', {}).items():
                print(f"  更新 {standard} 标准的relations...")
                
                for rel in relations:
                    source_id = rel.get('source_id') or rel.get('source')
                    target_id = rel.get('target_id') or rel.get('target')
                    
                    if not source_id or not target_id:
                        continue
                    
                    # 更新关系的元数据
                    rel_type = rel.get('type', rel.get('relation_type', 'REFERENCES')).upper()
                    
                    result = session.run(f"""
                        MATCH (s:Chunk {{id: $source_id}})-[r:{rel_type}]->(t:Chunk {{id: $target_id}})
                        SET r.standard = $standard
                        RETURN r
                    """,
                    source_id=source_id,
                    target_id=target_id,
                    standard=standard
                    )
                    
                    if result.single():
                        total_updated_relations += 1
            
            print(f"Neo4j更新完成: {total_updated_chunks} chunks, {total_updated_relations} relations")
            
    except Exception as e:
        print(f"Neo4j更新失败: {e}")
        logging.error(f"Neo4j update failed: {e}")
    
    finally:
        driver.close()


def main():
    parser = argparse.ArgumentParser(description='将旧版数据迁移到多标准格式')
    parser.add_argument('-c', '--config', default='../config.yaml', help='配置文件路径')
    parser.add_argument('--chunk-dir', default='../chunks', help='旧版chunks目录')
    parser.add_argument('--rel-dir', default='../rels', help='旧版relations目录')
    parser.add_argument('--backup-dir', default='../backup', help='备份目录')
    parser.add_argument('--update-neo4j', action='store_true', help='是否更新Neo4j数据库')
    parser.add_argument('--dry-run', action='store_true', help='试运行模式，不实际移动文件')
    parser.add_argument('--auto-detect', action='store_true', help='自动检测文件的标准体系')
    parser.add_argument('--default-standard', default='GB', help='默认标准体系（当无法自动检测时）')
    
    args = parser.parse_args()
    
    # 设置日志
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s %(levelname)s %(message)s'
    )
    
    print("🔄 开始多标准数据迁移...")
    
    # 读取配置
    cfg = read_config(args.config)
    standards_cfg = cfg.get('standards', {})
    
    if not standards_cfg:
        print("❌ 配置文件中未找到standards配置")
        return
    
    chunk_dir = Path(args.chunk_dir)
    rel_dir = Path(args.rel_dir)
    backup_dir = Path(args.backup_dir)
    
    # 检查目录
    if not chunk_dir.exists() and not rel_dir.exists():
        print(f"❌ 源目录不存在: {chunk_dir}, {rel_dir}")
        return
    
    # 备份现有数据
    if not args.dry_run:
        backup_existing_data(chunk_dir, rel_dir, backup_dir)
    
    # 迁移数据
    migrated_data = {
        'chunks': {},
        'relations': {}
    }
    
    # 处理chunk文件
    if chunk_dir.exists():
        print("\n📁 处理chunk文件...")
        
        for chunk_file in chunk_dir.glob('*.jsonl'):
            # 检测标准体系
            if args.auto_detect:
                standard = detect_standard_from_filename(chunk_file.name)
            else:
                standard = args.default_standard
            
            print(f"  文件 {chunk_file.name} -> 标准体系: {standard}")
            
            if not args.dry_run:
                target_chunk_dir = chunk_dir.parent / "chunks" / standard
                chunks = migrate_chunk_file(chunk_file, target_chunk_dir, standard, standards_cfg)
                
                if standard not in migrated_data['chunks']:
                    migrated_data['chunks'][standard] = []
                migrated_data['chunks'][standard].extend(chunks)
                
                # 删除原文件
                chunk_file.unlink()
    
    # 处理relation文件
    if rel_dir.exists():
        print("\n🔗 处理relation文件...")
        
        for rel_file in rel_dir.glob('*.jsonl'):
            # 检测标准体系
            if args.auto_detect:
                standard = detect_standard_from_filename(rel_file.name)
            else:
                standard = args.default_standard
            
            print(f"  文件 {rel_file.name} -> 标准体系: {standard}")
            
            if not args.dry_run:
                target_rel_dir = rel_dir.parent / "rels" / standard
                relations = migrate_rel_file(rel_file, target_rel_dir, standard)
                
                if standard not in migrated_data['relations']:
                    migrated_data['relations'][standard] = []
                migrated_data['relations'][standard].extend(relations)
                
                # 删除原文件
                rel_file.unlink()
    
    # 更新Neo4j数据库
    if args.update_neo4j and not args.dry_run:
        print("\n🗃️ 更新Neo4j数据库...")
        update_neo4j_data(cfg, migrated_data)
    
    # 输出统计信息
    print("\n📊 迁移统计:")
    for standard in migrated_data.get('chunks', {}):
        chunk_count = len(migrated_data['chunks'][standard])
        rel_count = len(migrated_data.get('relations', {}).get(standard, []))
        print(f"  {standard}: {chunk_count} chunks, {rel_count} relations")
    
    if args.dry_run:
        print("\n⚠️ 试运行模式，未实际移动文件")
    else:
        print("\n✅ 迁移完成！")
        print(f"📂 数据已按标准体系分类存放")
        print(f"💾 原始数据已备份到: {backup_dir}")


if __name__ == '__main__':
    main()
