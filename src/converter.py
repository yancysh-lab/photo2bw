"""
Photo2BW - 彩色图片转黑白工具
核心转换逻辑
"""
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter


def rgb_to_luminance(r, g, b):
    """
    标准亮度公式（ITU-R BT.601）
    比 Lab L 更轻量，适合快速处理
    """
    return 0.299 * r + 0.587 * g + 0.114 * b


def convert_to_grayscale(img: Image.Image, mode: str = "fine") -> Image.Image:
    """
    将彩色图片转换为黑白图片
    
    Args:
        img: PIL Image 对象
        mode: 转换模式
            - "fine": 细腻灰度，保留最多细节
            - "high_contrast": 高对比度
            - "diary": 缩图日记风
    
    Returns:
        黑白 PIL Image 对象
    """
    if mode == "fine":
        # 方法1: 使用 Lab L 通道（感知亮度，最符合人眼）
        # 先转换为 LAB 色彩空间
        lab = img.convert('L')  # 直接灰度
        # 使用 Pillow 的灰度转换，内部使用 ITU-R BT.601 标准
        return lab
    
    elif mode == "high_contrast":
        # 方法2: 高对比度
        gray = img.convert('L')
        # 增强对比度
        enhancer = ImageEnhance.Contrast(gray)
        return enhancer.enhance(1.5)
    
    elif mode == "diary":
        # 方法3: 日记风 - 低对比度 + 轻微模糊 + 噪点
        gray = img.convert('L')
        # 降低对比度
        enhancer = ImageEnhance.Contrast(gray)
        gray = enhancer.enhance(0.7)
        # 轻微模糊
        gray = gray.filter(ImageFilter.GaussianBlur(radius=0.5))
        # 添加轻微噪点
        arr = np.array(gray, dtype=np.float32)
        noise = np.random.normal(0, 5, arr.shape)
        arr = np.clip(arr + noise, 0, 255)
        return Image.fromarray(arr.astype(np.uint8))
    
    else:
        # 默认: 细腻灰度
        return img.convert('L')


def get_preview_thumbnail(img: Image.Image, max_size: int = 200) -> Image.Image:
    """
    获取预览缩略图
    """
    img.thumbnail((max_size, max_size), Image.LANCZOS)
    return img