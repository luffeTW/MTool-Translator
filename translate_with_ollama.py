import json
import requests
from tqdm import tqdm
import os

def translate_text(japanese_text, model="sakura", max_tokens=256):
    """使用Ollama API翻译日文到中文"""
    # Sakura模型的专用提示格式
    prompt = f"""<|im_start|>system
你是一个轻小说翻译模型，可以流畅通顺地以日本轻小说的风格将日文翻译成简体中文，并联系上下文正确使用人称代词，不擅自添加原文中没有的代词。<|im_end|>
<|im_start|>user
将下面的日文文本翻译成中文：
{japanese_text}<|im_end|>
<|im_start|>assistant
"""
    
    try:
        response = requests.post(
            'http://localhost:11434/api/generate',
            json={
                'model': model,
                'prompt': prompt,
                'stream': False,
                'options': {
                    'temperature': 0.1,
                    'top_p': 0.3,
                    'top_k': 40,
                    'num_predict': max_tokens,
                    'stop': ['<|im_end|>', '<|im_start|>', '\n\n']
                }
            },
            timeout=120
        )
        
        if response.status_code == 200:
            result = response.json()
            translated = result.get('response', '').strip()
            return translated
        else:
            print(f"API错误: {response.status_code}")
            return japanese_text  # 失败时返回原文
            
    except Exception as e:
        print(f"翻译出错: {str(e)}")
        return japanese_text  # 失败时返回原文

def translate_json_file(input_file, output_file, model="sakura", start_from=0, save_interval=50):
    """翻译JSON文件中的内容"""
    
    # 测试Ollama连接
    print("测试Ollama连接...")
    try:
        response = requests.get('http://localhost:11434/api/tags', timeout=5)
        if response.status_code == 200:
            models = response.json().get('models', [])
            model_names = [m['name'] for m in models]
            print(f"✓ Ollama已连接，可用模型: {', '.join(model_names)}")
            if model not in model_names and f"{model}:latest" not in model_names:
                print(f"⚠ 警告: 模型 '{model}' 未找到，请确认模型名称")
        else:
            print("✗ 无法连接到Ollama")
            return
    except Exception as e:
        print(f"✗ 无法连接到Ollama: {str(e)}")
        print("请确保Ollama正在运行 (ollama serve)")
        return
    
    # 读取输入文件
    print(f"\n读取文件: {input_file}")
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # 如果输出文件已存在，加载已翻译的内容
    translated_data = {}
    if os.path.exists(output_file):
        print(f"检测到已存在的翻译文件，加载中...")
        with open(output_file, 'r', encoding='utf-8') as f:
            try:
                translated_data = json.load(f)
                print(f"已加载 {len(translated_data)} 条翻译记录")
            except json.JSONDecodeError:
                print("翻译文件为空或格式错误，将从头开始")
                translated_data = {}
    
    total = len(data)
    print(f"总共需要翻译 {total} 条记录")
    print(f"已完成 {len(translated_data)} 条")
    print(f"剩余 {total - len(translated_data)} 条\n")
    
    items = list(data.items())
    
    # 从指定位置开始翻译
    for idx, (key, value) in enumerate(tqdm(items[start_from:], initial=start_from, total=total, desc="翻译进度"), start=start_from):
        # 如果已经翻译过，跳过
        if key in translated_data:
            continue
        
        try:
            # 翻译文本
            translated = translate_text(value, model=model)
            translated_data[key] = translated
            
            # 每隔一定数量保存一次
            if (idx + 1) % save_interval == 0:
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(translated_data, f, ensure_ascii=False, indent=4)
                tqdm.write(f"✓ 已保存进度: {idx + 1}/{total}")
        
        except KeyboardInterrupt:
            print("\n\n用户中断，保存当前进度...")
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(translated_data, f, ensure_ascii=False, indent=4)
            print(f"已保存 {len(translated_data)} 条记录")
            print(f"下次可以从第 {len(translated_data)} 条继续")
            return
            
        except Exception as e:
            print(f"\n翻译出错 (索引 {idx}): {key}")
            print(f"错误信息: {str(e)}")
            # 保存当前进度
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(translated_data, f, ensure_ascii=False, indent=4)
            print("已保存当前进度")
            # 继续处理下一条，不中断
            continue
    
    # 最终保存
    print("\n保存翻译结果...")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(translated_data, f, ensure_ascii=False, indent=4)
    
    print(f"\n✓ 翻译完成！已保存到: {output_file}")
    print(f"总计翻译: {len(translated_data)} 条记录")

if __name__ == "__main__":
    # 配置参数
    input_file = "data/2.Filterd.json"  # 输入的过滤后文件
    output_file = "data/3.translated.json"  # 输出的翻译文件
    model = "hf.co/SakuraLLM/Sakura-14B-Qwen2.5-v1.0-GGUF:latest"  # Ollama中的模型名称
    
    # 如果需要从某个位置继续翻译，设置 start_from
    # 例如：start_from=1000 表示从第1000条开始
    start_from = 0
    
    # 每翻译多少条保存一次（防止意外中断丢失进度）
    save_interval = 50
    
    print("=" * 60)
    print("Ollama 翻译工具")
    print("=" * 60)
    
    translate_json_file(
        input_file=input_file,
        output_file=output_file,
        model=model,
        start_from=start_from,
        save_interval=save_interval
    )
