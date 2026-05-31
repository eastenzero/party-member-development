import subprocess
from PIL import Image, ImageDraw, ImageFont
import os

def get_git_log():
    try:
        # 格式化输出：哈希 提交日期 提交信息
        cmd = ["git", "log", "--graph", "--oneline", "--all", "--decorate"]
        result = subprocess.run(cmd, capture_mode=True, text=True, encoding='utf-8')
        return result.stdout
    except Exception as e:
        return f"Error getting git log: {e}"

def create_git_image(text, output_path):
    # 配置
    font_path = "C:/Windows/Fonts/msyh.ttc" # 微软雅黑
    if not os.path.exists(font_path):
        font_path = "C:/Windows/Fonts/simhei.ttf" # 黑体兜底
        
    font_size = 18
    line_spacing = 6
    padding = 40
    
    try:
        font = ImageFont.truetype(font_path, font_size)
    except:
        font = ImageFont.load_default()
        
    lines = text.splitlines()
    
    # 计算画布大小
    max_w = 0
    total_h = padding * 2
    
    # 模拟渲染测量宽度
    temp_img = Image.new('RGB', (1, 1))
    temp_draw = ImageDraw.Draw(temp_img)
    
    for line in lines:
        bbox = temp_draw.textbbox((0, 0), line, font=font)
        w = bbox[2] - bbox[0]
        max_w = max(max_w, w)
        total_h += (bbox[3] - bbox[1]) + line_spacing
        
    width = max_w + padding * 2
    height = total_h
    
    # 创建图片 (深色终端风格)
    bg_color = (30, 30, 30) # VS Code 风格背景
    text_color = (204, 204, 204) # 浅灰文字
    
    img = Image.new('RGB', (int(width), int(height)), color=bg_color)
    draw = ImageDraw.Draw(img)
    
    y = padding
    for line in lines:
        draw.text((padding, y), line, fill=text_color, font=font)
        bbox = draw.textbbox((0, 0), line, font=font)
        y += (bbox[3] - bbox[1]) + line_spacing
        
    img.save(output_path)
    print(f"Git log screenshot saved to: {output_path}")

if __name__ == "__main__":
    log_text = get_git_log()
    os.makedirs("screenshots_rich", exist_ok=True)
    create_git_image(log_text, "screenshots_rich/10_git_log_rich.png")
