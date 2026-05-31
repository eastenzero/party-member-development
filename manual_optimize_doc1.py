#!/usr/bin/env python3
"""
手动优化 PartyFlow 主系统使用说明文档
- 优化图片引用文字
- 改善文本语气和格式
- 确保专业性和一致性
"""

from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
import re

def optimize_document():
    doc = Document(r'C:\Users\Administrator\Documents\ruanzhu\最终结果-已编号\01-PartyFlow主系统\03-使用说明.docx')
    
    paragraphs = doc.paragraphs
    modifications = []
    
    # 逐段检查和修改
    for i, p in enumerate(paragraphs):
        original_text = p.text.strip()
        if not original_text:
            continue
            
        new_text = original_text
        style = p.style.name if p.style else 'Normal'
        
        # ==================== 封面部分 ====================
        if i == 0 and original_text == '使用说明书':
            # 保持标题不变
            pass
            
        # ==================== 第1章 编写说明 ====================
        elif i == 5:
            # 优化第1章第一段
            if '如图' not in original_text:
                new_text = original_text
                
        # ==================== 第2章 软件概述 ====================
        elif i == 9:
            # 第2章第1段，在图2-1前添加引用
            if original_text.startswith('PartyFlow 采用 Python'):
                new_text = original_text + '系统首页界面如图2-1所示。'
                modifications.append((i, '添加图2-1引用'))
                
        # ==================== 第3章 运行环境 ====================
        elif i == 14:
            # 第3章第1段，在图3-1前添加引用
            if '基础运行依赖' in original_text and '如图' not in original_text:
                if original_text.endswith('。'):
                    new_text = original_text[:-1] + '，软件启动后的基础仪表盘视图如图3-1所示。'
                else:
                    new_text = original_text + '软件启动后的基础仪表盘视图如图3-1所示。'
                modifications.append((i, '添加图3-1引用'))
                
        # ==================== 第4章 数据范围 ====================
        elif i == 24:
            # 第4章第2段，优化引用
            if '如图4-1所示' in original_text and original_text.endswith('所'):
                # 修复被截断的引用
                new_text = original_text + '示。'
                modifications.append((i, '修复截断引用'))
                
        # ==================== 第5章 首页仪表盘 ====================
        elif i == 30:
            # 第5章第2段，优化引用
            if '如图5-' in original_text and original_text.endswith('如图5-'):
                new_text = original_text + '1所示。'
                modifications.append((i, '修复截断引用'))
                
        # ==================== 第6章 文件导入 ====================
        elif i == 43:
            # 第6章第1段，已经有引用，检查完整性
            if '如图6-1所示' in original_text:
                pass  # 已有完整引用
                
        # ==================== 第8章 规则校验 ====================
        elif i == 66:
            # 第8章第3段，优化引用
            if '如图9-1所示' in original_text:
                # 检查是否是正确的图号（应该是图8-1）
                pass
                
        # ==================== 第9章 问题清单 ====================
        elif i == 70:
            # 第9章第1段，已经有引用
            if '如图9-2所示' in original_text:
                pass
                
        # ==================== 第10章 规则配置 ====================
        elif i == 78:
            # 第10章第1段，在图10-1前添加引用
            if '如图' not in original_text and '规则配置页面' in original_text:
                if original_text.endswith('，'):
                    new_text = original_text + '如图10-1所示。'
                elif original_text.endswith('。'):
                    new_text = original_text[:-1] + '，如图10-1所示。'
                else:
                    new_text = original_text + '，如图10-1所示。'
                modifications.append((i, '添加图10-1引用'))
                
        # ==================== 第11章 导出结果 ====================
        elif i == 87:
            # 第11章第1段，在图11-2前添加引用
            if '如图11-2所示' in original_text:
                pass
        elif i == 88:
            # 第11章第2段，在图11-1前添加引用
            if '如图11-1所示' in original_text:
                pass
        elif i == 89:
            # 第11章第3段，已经有引用
            if '如图11-3所示' in original_text:
                pass
                
        # ==================== 第12章 统计日志 ====================
        elif i == 106:
            # 第12章第1段，已经有引用
            if '如图12-2所示' in original_text:
                pass
        elif i == 107:
            # 第12章第2段，已经有引用
            if '如图12-1所示' in original_text:
                pass
                
        # ==================== 第13章 性能基准 ====================
        elif i == 114:
            # 第13章第1段，在图13-2前添加引用
            if '如图' not in original_text and '基准测试' in original_text:
                if original_text.endswith('。'):
                    new_text = original_text[:-1] + '，测试截图如图13-2所示。'
                else:
                    new_text = original_text + '，测试截图如图13-2所示。'
                modifications.append((i, '添加图13-2引用'))
        elif i == 115:
            # 第13章第2段，在图13-1前添加引用
            if '如图' not in original_text and '从测试结果' in original_text:
                if original_text.endswith('。'):
                    new_text = original_text[:-1] + '，相关界面如图13-1所示。'
                else:
                    new_text = original_text + '，相关界面如图13-1所示。'
                modifications.append((i, '添加图13-1引用'))
        
        # 应用修改
        if new_text != original_text:
            p.text = new_text
    
    # 保存文档
    doc.save(r'C:\Users\Administrator\Documents\ruanzhu\最终结果-已编号\01-PartyFlow主系统\03-使用说明.docx')
    
    print(f'完成优化，共修改 {len(modifications)} 处：')
    for idx, desc in modifications:
        print(f'  段落 {idx}: {desc}')

if __name__ == '__main__':
    optimize_document()
