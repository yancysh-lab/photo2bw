"""
Photo2BW - GUI 主界面
"""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

import tkinter as tk
from tkinter import filedialog, ttk, messagebox
from PIL import Image, ImageTk
import threading

from converter import convert_to_grayscale, get_preview_thumbnail


class Photo2BWApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Photo2BW - 彩色转黑白")
        self.root.geometry("700x600")
        
        self.current_image = None
        self.current_image_path = None
        self.output_dir = None
        self.batch_files = []
        
        self.setup_ui()
    
    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        title_label = ttk.Label(main_frame, text="Photo2BW - 彩色图片转黑白工具", font=("Microsoft YaHei", 14, "bold"))
        title_label.pack(pady=(0, 15))
        
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(btn_frame, text="选择单张图片", command=self.select_single_image).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="选择文件夹(批量)", command=self.select_folder).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="选择输出目录", command=self.select_output_dir).pack(side=tk.LEFT, padx=5)
        
        preview_frame = ttk.Frame(main_frame)
        preview_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        ttk.Label(preview_frame, text="原图").pack()
        self.original_label = ttk.Label(preview_frame, text="请选择图片", relief=tk.SUNKEN, padding=10)
        self.original_label.pack(side=tk.LEFT, padx=10)
        
        ttk.Label(preview_frame, text="黑白预览").pack()
        self.preview_label = ttk.Label(preview_frame, text="预览", relief=tk.SUNKEN, padding=10)
        self.preview_label.pack(side=tk.LEFT, padx=10)
        
        self.info_label = ttk.Label(main_frame, text="")
        self.info_label.pack(pady=5)
        
        self.mode_var = tk.StringVar(value="fine")
        mode_frame = ttk.Frame(main_frame)
        mode_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(mode_frame, text="转换模式:").pack(side=tk.LEFT)
        mode_combo = ttk.Combobox(mode_frame, textvariable=self.mode_var, values=["细腻灰度", "高对比度", "缩图日记风"], state="readonly", width=15)
        mode_combo.pack(side=tk.LEFT, padx=5)
        mode_combo.bind("<<ComboboxSelected>>", self.on_mode_changed)
        
        self.convert_btn = ttk.Button(main_frame, text="开始转换", command=self.start_conversion, state=tk.DISABLED)
        self.convert_btn.pack(pady=10)
        
        self.progress = ttk.Progressbar(main_frame, mode="determinate", length=300)
        self.progress.pack(pady=5)
        self.progress["value"] = 0
        
        self.status_label = ttk.Label(main_frame, text="就绪")
        self.status_label.pack(pady=5)
    
    def select_single_image(self):
        path = filedialog.askopenfilename(filetypes=[
            ("图片文件", "*.jpg *.jpeg *.png *.bmp *.gif *.tiff"),
            ("所有文件", "*.*")
        ])
        if path:
            self.current_image_path = path
            self.load_image(path)
    
    def select_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.batch_files = []
            for f in os.listdir(folder):
                if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff')):
                    self.batch_files.append(os.path.join(folder, f))
            
            if self.batch_files:
                self.info_label.config(text=f"已选择 {len(self.batch_files)} 张图片")
                self.current_image_path = self.batch_files[0]
                self.load_image(self.current_image_path)
                self.convert_btn.config(state=tk.NORMAL)
            else:
                messagebox.showwarning("警告", "文件夹中没有找到图片")
    
    def select_output_dir(self):
        self.output_dir = filedialog.askdirectory()
        if self.output_dir:
            self.info_label.config(text=f"输出目录: {self.output_dir}")
    
    def load_image(self, path):
        try:
            self.current_image = Image.open(path)
            self.original_tk = self.get_tk_image(self.current_image, 200)
            self.original_label.config(image=self.original_tk, text="")
            
            mode_map = {"细腻灰度": "fine", "高对比度": "high_contrast", "缩图日记风": "diary"}
            mode = mode_map.get(self.mode_var.get(), "fine")
            preview_img = convert_to_grayscale(self.current_image.copy(), mode)
            self.preview_tk = self.get_tk_image(preview_img, 200)
            self.preview_label.config(image=self.preview_tk, text="")
            
            self.convert_btn.config(state=tk.NORMAL)
        except Exception as e:
            messagebox.showerror("错误", f"加载图片失败: {str(e)}")
    
    def get_tk_image(self, pil_img, max_size):
        thumb = get_preview_thumbnail(pil_img.copy(), max_size)
        return ImageTk.PhotoImage(thumb)
    
    def on_mode_changed(self, event=None):
        if self.current_image_path and self.current_image:
            mode_map = {"细腻灰度": "fine", "高对比度": "high_contrast", "缩图日记风": "diary"}
            mode = mode_map.get(self.mode_var.get(), "fine")
            preview_img = convert_to_grayscale(self.current_image.copy(), mode)
            self.preview_tk = self.get_tk_image(preview_img, 200)
            self.preview_label.config(image=self.preview_tk, text="")
    
    def start_conversion(self):
        mode_map = {"细腻灰度": "fine", "高对比度": "high_contrast", "缩图日记风": "diary"}
        mode = mode_map.get(self.mode_var.get(), "fine")
        
        if self.batch_files:
            self.convert_btn.config(state=tk.DISABLED)
            thread = threading.Thread(target=self.batch_convert, args=(mode,))
            thread.start()
        else:
            self.single_convert(mode)
    
    def single_convert(self, mode):
        if not self.current_image_path:
            return
        
        try:
            img = Image.open(self.current_image_path)
            bw = convert_to_grayscale(img, mode)
            
            base, ext = os.path.splitext(self.current_image_path)
            if self.output_dir:
                basename = os.path.basename(self.current_image_path)
                name, _ = os.path.splitext(basename)
                out_path = os.path.join(self.output_dir, f"{name}_bw.png")
            else:
                out_path = f"{base}_bw.png"
            
            bw.save(out_path, "PNG")
            self.status_label.config(text=f"已保存: {out_path}")
            messagebox.showinfo("完成", f"转换完成!\n保存至: {out_path}")
        except Exception as e:
            messagebox.showerror("错误", f"转换失败: {str(e)}")
    
    def batch_convert(self, mode):
        total = len(self.batch_files)
        success = 0
        
        for i, path in enumerate(self.batch_files):
            try:
                img = Image.open(path)
                bw = convert_to_grayscale(img, mode)
                
                basename = os.path.basename(path)
                name, _ = os.path.splitext(basename)
                
                if self.output_dir:
                    out_path = os.path.join(self.output_dir, f"{name}_bw.png")
                else:
                    folder = os.path.dirname(path)
                    out_path = os.path.join(folder, f"{name}_bw.png")
                
                bw.save(out_path, "PNG")
                success += 1
            except Exception as e:
                print(f"转换失败 {path}: {e}")
            
            self.root.after(0, self.update_progress, i + 1, total)
        
        self.root.after(0, self.batch_complete, success, total)
    
    def update_progress(self, current, total):
        self.progress["value"] = (current / total) * 100
        self.status_label.config(text=f"进度: {current}/{total}")
    
    def batch_complete(self, success, total):
        self.progress["value"] = 100
        self.status_label.config(text=f"完成: {success}/{total}")
        self.convert_btn.config(state=tk.NORMAL)
        messagebox.showinfo("完成", f"批量转换完成!\n成功: {success}/{total}")


def main():
    root = tk.Tk()
    app = Photo2BWApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()