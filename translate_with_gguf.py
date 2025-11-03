import json
from ctransformers import AutoModelForCausalLM
from tqdm import tqdm
import os

def load_model(model_path):
    """加载GGUF模型"""
    print(f"正在加载模型: {model_path}")
    try:
        # 先尝试使用GPU
        print("尝试使用GPU加载模型...")
        llm = AutoModelForCausalLM.from_pretrained(
            model_path,
            model_type='qwen2',
            gpu_layers=50,  # 使用GPU，加载50层到GPU
            context_length=4096
        )
        print("模型已加载到GPU！")
    except Exception as e:
        print(f"GPU加载失败: {e}")
        print("切换到CPU模式...")
        llm = AutoModelForCausalLM.from_pretrained(
            model_path,
            model_type='qwen2',
            gpu_layers=0,  # CPU模式
            context_length=4096
        )
        print("模型已加载到CPU！")
    return llm

def translate_text(llm, japanese_text, max_tokens=256):
    """使用模型翻译日文到中文"""
    # Sakura模型的专用提示格式
    prompt = f"""<|im_start|>system
你是一个轻小说翻译模型，可以流畅通顺地以日本轻小说的风格将日文翻译成简体中文，并联系上下文正确使用人称代词，不擅自添加原文中没有的代词。<|im_end|>
<|im_start|>user
将下面的日文文本翻译成中文：
{japanese_text}<|im_end|>
<|im_start|>assistant
"""
    
    translated = llm(
        prompt,
        max_new_tokens=max_tokens,
        temperature=0.1,
        top_p=0.3,
        top_k=40,
        repetition_penalty=1.0,
        stop=["<|im_end|>", "<|im_start|>", "\n\n"]
    )
    
    # 清理输出
    translated = translated.strip()
    
    return translated

def translate_json_file(input_file, output_file, model_path, start_from=0, save_interval=50):
    """翻译JSON文件中的内容"""
    # 加载模型
    llm = load_model(model_path)
    
    # 读取输入文件
    print(f"读取文件: {input_file}")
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
    
    items = list(data.items())
    
    # 从指定位置开始翻译
    for idx, (key, value) in enumerate(tqdm(items[start_from:], initial=start_from, total=total), start=start_from):
        # 如果已经翻译过，跳过
        if key in translated_data:
            continue
        
        try:
            # 翻译文本
            translated = translate_text(llm, value)
            translated_data[key] = translated
            
            # 每隔一定数量保存一次
            if (idx + 1) % save_interval == 0:
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(translated_data, f, ensure_ascii=False, indent=4)
                print(f"\n已保存进度: {idx + 1}/{total}")
        
        except Exception as e:
            print(f"\n翻译出错 (索引 {idx}): {key}")
            print(f"错误信息: {str(e)}")
            # 保存当前进度
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(translated_data, f, ensure_ascii=False, indent=4)
            print("已保存当前进度，可以使用 start_from 参数继续")
            raise
    
    # 最终保存
    print("\n保存翻译结果...")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(translated_data, f, ensure_ascii=False, indent=4)
    
    print(f"翻译完成！已保存到: {output_file}")
    print(f"总计翻译: {len(translated_data)} 条记录")

if __name__ == "__main__":
    # 配置参数
    input_file = "data/2.Filterd.json"  # 输入的过滤后文件
    output_file = "data/3.translated.json"  # 输出的翻译文件
    model_path = "model/sakura-14b-qwen2.5-v1.0-iq4xs.gguf"  # 模型路径
    
    # 如果需要从某个位置继续翻译，设置 start_from
    # 例如：start_from=1000 表示从第1000条开始
    start_from = 0
    
    # 每翻译多少条保存一次（防止意外中断丢失进度）
    save_interval = 50
    
    translate_json_file(
        input_file=input_file,
        output_file=output_file,
        model_path=model_path,
        start_from=start_from,
        save_interval=save_interval
    )
