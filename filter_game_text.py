import json
import re

def contains_japanese_or_kanji(text):
    """检查文本是否包含日文平假名、片假名或汉字"""
    # 日文平假名: \u3040-\u309F
    # 日文片假名: \u30A0-\u30FF
    # 汉字(CJK统一表意文字): \u4E00-\u9FFF
    japanese_pattern = re.compile(r'[\u3040-\u309F\u30A0-\u30FF\u4E00-\u9FFF]')
    return bool(japanese_pattern.search(text))

def is_non_game_text(key):
    """判断是否为非游戏文本（如系统标签、技术标记等）"""
    non_game_patterns = [
        r'^_\d+',  # 以下划线+数字开头的技术标记
        r'^Event\d+$',  # Event后跟纯数字
        r'^ActiveMessage:',  # ActiveMessage标签（保留，因为这些是游戏内消息）
        r'^EV[０-９0-9]',  # EV开头的事件标记
        r'^NPC[HＨ]?[：:]',  # NPC标记
    ]
    
    # 对于某些特殊标记，我们实际上想保留它们（如果包含游戏文本）
    # 所以这里只过滤纯技术标记
    if re.match(r'^_\d+scripts?$', key):
        return True
    if re.match(r'^Event\d+$', key):
        return True
        
    return False

def filter_game_text(input_file, output_file):
    """过滤并保留游戏文本"""
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    filtered_data = {}
    stats = {
        'total': len(data),
        'filtered': 0,
        'kept': 0,
        'non_game': 0,
        'no_japanese': 0
    }
    
    for key, value in data.items():
        # 跳过纯技术标记
        if is_non_game_text(key):
            stats['non_game'] += 1
            continue
            
        # 检查键或值是否包含日文/汉字
        if contains_japanese_or_kanji(key) or contains_japanese_or_kanji(value):
            filtered_data[key] = value
            stats['kept'] += 1
        else:
            stats['no_japanese'] += 1
    
    stats['filtered'] = stats['total'] - stats['kept']
    
    # 保存过滤后的数据
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(filtered_data, f, ensure_ascii=False, indent=4)
    
    # 打印统计信息
    print(f"过滤完成！")
    print(f"总条目数: {stats['total']}")
    print(f"保留条目: {stats['kept']}")
    print(f"过滤条目: {stats['filtered']}")
    print(f"  - 非游戏文本: {stats['non_game']}")
    print(f"  - 不含日文/汉字: {stats['no_japanese']}")
    print(f"\n输出文件: {output_file}")

if __name__ == "__main__":
    input_file = "data/1.ManualTransFile.json"
    output_file = "2.Filterd.json"
    filter_game_text(input_file, output_file)
