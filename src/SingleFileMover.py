import os
import sys
import shutil
import datetime
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk

# 柔和與清新的色彩配置、極簡主義設定
ctk.set_appearance_mode("System")

class ElegantCard(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        # 微妙的邊框與純白/深色背景，創造輕盈的卡片浮動感
        super().__init__(master, corner_radius=16, fg_color=("white", "#1C1C1E"), border_width=1, border_color=("#E5E5EA", "#38383A"), **kwargs)

class SingleFileMoverApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("檔案整理助手")
        self.geometry("760x720")
        self.minsize(700, 640)
        # 背景色設定：淺色模式下使用極淡的灰白色，深色模式下使用純黑
        self.configure(fg_color=("#F5F5F7", "#000000")) 
        
        if getattr(sys, 'frozen', False):
            default_dir = os.path.dirname(sys.executable)
        else:
            default_dir = os.path.dirname(os.path.abspath(__file__))
            
        self.source_dir = tk.StringVar(value=default_dir)
        self.target_name = tk.StringVar(value="SingleFile")  # 預設改為 SingleFile
        self.delete_empty = tk.BooleanVar(value=True)
        self.save_log = tk.BooleanVar(value=False)
        self.extract_to_root = tk.BooleanVar(value=False)    # 新增：是否直接提取到主目錄
        
        self.setup_ui()
        
    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # --- Header (清晰的資訊層次結構) ---
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, padx=40, pady=(40, 20), sticky="ew")
        
        # 讓標題區塊充滿空間，並將幫助按鈕推至右側
        self.header_frame.grid_columnconfigure(1, weight=1)
        
        self.title_container = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        self.title_container.grid(row=0, column=0, sticky="w")

        self.title_label = ctk.CTkLabel(self.title_container, text="檔案整理", font=ctk.CTkFont(family="Microsoft JhengHei UI", size=34, weight="bold"), text_color=("#1D1D1F", "#F5F5F7"))
        self.title_label.pack(side="left")
        
        self.subtitle_label = ctk.CTkLabel(self.title_container, text="優雅地提取單一檔案，保持工作區純粹。", text_color=("#86868B", "#98989D"), font=ctk.CTkFont(family="Microsoft JhengHei UI", size=15))
        self.subtitle_label.pack(side="left", padx=20, pady=(12, 0))

        # 精緻圓角的幫助按鈕
        self.help_btn = ctk.CTkButton(self.header_frame, text="?", width=36, height=36, corner_radius=18, 
                                      fg_color=("white", "#1C1C1E"), border_width=1, border_color=("#E5E5EA", "#38383A"),
                                      text_color=("#007AFF", "#0A84FF"), hover_color=("#F2F2F7", "#2C2C2E"), 
                                      font=ctk.CTkFont(family="Microsoft JhengHei UI", size=16, weight="bold"),
                                      command=self.show_help)
        self.help_btn.grid(row=0, column=1, sticky="e")

        # --- Settings Card (模組化卡片佈局與留白) ---
        self.settings_frame = ElegantCard(self)
        self.settings_frame.grid(row=1, column=0, padx=40, pady=10, sticky="ew")
        self.settings_frame.grid_columnconfigure(1, weight=1)

        # 目錄選擇
        self.dir_label = ctk.CTkLabel(self.settings_frame, text="目標主目錄", font=ctk.CTkFont(family="Microsoft JhengHei UI", size=14, weight="bold"), text_color=("#1D1D1F", "#E5E5EA"))
        self.dir_label.grid(row=0, column=0, padx=25, pady=(30, 15), sticky="w")
        
        self.dir_entry = ctk.CTkEntry(self.settings_frame, textvariable=self.source_dir, height=44, corner_radius=10, border_width=1, border_color=("#D1D1D6", "#48484A"), fg_color=("#F2F2F7", "#1C1C1E"), font=ctk.CTkFont(size=14))
        self.dir_entry.grid(row=0, column=1, padx=(0, 15), pady=(30, 15), sticky="ew")
        
        self.browse_btn = ctk.CTkButton(self.settings_frame, text="瀏覽", command=self.browse_source, width=90, height=44, corner_radius=10, fg_color=("#E5E5EA", "#38383A"), text_color=("#1D1D1F", "#F5F5F7"), hover_color=("#D1D1D6", "#48484A"), font=ctk.CTkFont(family="Microsoft JhengHei UI", size=14, weight="bold"))
        self.browse_btn.grid(row=0, column=2, padx=(0, 25), pady=(30, 15))

        # 新資料夾名稱
        self.target_label = ctk.CTkLabel(self.settings_frame, text="輸出資料夾", font=ctk.CTkFont(family="Microsoft JhengHei UI", size=14, weight="bold"), text_color=("#1D1D1F", "#E5E5EA"))
        self.target_label.grid(row=1, column=0, padx=25, pady=(0, 15), sticky="w")
        
        self.target_entry = ctk.CTkEntry(self.settings_frame, textvariable=self.target_name, height=44, corner_radius=10, border_width=1, border_color=("#D1D1D6", "#48484A"), fg_color=("#F2F2F7", "#1C1C1E"), font=ctk.CTkFont(size=14))
        self.target_entry.grid(row=1, column=1, columnspan=2, padx=(0, 25), pady=(0, 15), sticky="ew")

        # 直接提取到主目錄選項
        self.extract_to_root_checkbox = ctk.CTkCheckBox(self.settings_frame, text="直接提取到主目錄 (不建立新資料夾)", 
                                                        variable=self.extract_to_root, command=self.toggle_target_entry,
                                                        font=ctk.CTkFont(family="Microsoft JhengHei UI", size=13),
                                                        fg_color=("#007AFF", "#0A84FF"), hover_color=("#0056B3", "#0064C8"))
        self.extract_to_root_checkbox.grid(row=2, column=1, columnspan=2, padx=(0, 25), pady=(0, 30), sticky="w")

        # --- Log Area (沉浸式體驗，適當比例) ---
        self.log_area = ctk.CTkTextbox(self, corner_radius=16, border_width=1, border_color=("#E5E5EA", "#38383A"), fg_color=("white", "#1C1C1E"), font=ctk.CTkFont(family="Consolas", size=13), text_color=("#333333", "#CCCCCC"))
        self.log_area.grid(row=2, column=0, padx=40, pady=(15, 15), sticky="nsew")
        self.log_area.configure(state="disabled")

        # --- Bottom Controls (自然聚焦於核心功能) ---
        self.bottom_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.bottom_frame.grid(row=3, column=0, padx=40, pady=(10, 40), sticky="ew")
        self.bottom_frame.grid_columnconfigure(0, weight=1)
        self.bottom_frame.grid_columnconfigure(1, weight=0)

        self.switches_frame = ctk.CTkFrame(self.bottom_frame, fg_color="transparent")
        self.switches_frame.grid(row=0, column=0, sticky="w")

        # 柔和清新色彩的 Switch
        self.delete_checkbox = ctk.CTkSwitch(self.switches_frame, text="自動清理空白資料夾", variable=self.delete_empty, font=ctk.CTkFont(family="Microsoft JhengHei UI", size=14), progress_color=("#34C759", "#30D158"), button_color=("#FFFFFF", "#FFFFFF"), button_hover_color=("#F2F2F7", "#E5E5EA"))
        self.delete_checkbox.pack(anchor="w", pady=(0, 12))

        self.log_checkbox = ctk.CTkSwitch(self.switches_frame, text="匯出執行日誌 (.txt)", variable=self.save_log, font=ctk.CTkFont(family="Microsoft JhengHei UI", size=14), progress_color=("#007AFF", "#0A84FF"), button_color=("#FFFFFF", "#FFFFFF"), button_hover_color=("#F2F2F7", "#E5E5EA"))
        self.log_checkbox.pack(anchor="w")

        # Primary Action Button (精緻圓角與細膩微交互)
        self.start_btn = ctk.CTkButton(self.bottom_frame, text="開始執行", command=self.process_files, width=180, height=54, corner_radius=27, font=ctk.CTkFont(family="Microsoft JhengHei UI", size=18, weight="bold"), fg_color=("#007AFF", "#0A84FF"), hover_color=("#0056B3", "#0064C8"))
        self.start_btn.grid(row=0, column=1, sticky="e")

    def toggle_target_entry(self):
        # 切換輸入框的啟用/禁用狀態
        if self.extract_to_root.get():
            self.target_entry.configure(state="disabled", fg_color=("#E5E5EA", "#38383A"))
        else:
            self.target_entry.configure(state="normal", fg_color=("#F2F2F7", "#1C1C1E"))

    def show_help(self):
        # 建立一個同等優雅的幫助視窗
        help_window = ctk.CTkToplevel(self)
        help_window.title("使用說明")
        help_window.geometry("540x500")
        help_window.minsize(540, 500)
        
        # 設定為強制回應對話框 (Modal)
        help_window.transient(self)
        help_window.grab_set()

        # 套用相同的柔和背景色
        help_window.configure(fg_color=("#F5F5F7", "#000000"))

        title = ctk.CTkLabel(help_window, text="如何使用檔案整理助手", font=ctk.CTkFont(family="Microsoft JhengHei UI", size=22, weight="bold"), text_color=("#1D1D1F", "#F5F5F7"))
        title.pack(pady=(35, 20))

        help_text = (
            "1. 選擇主目錄\n"
            "   程式預設會選取自己所在的資料夾。您可以點擊「瀏覽」按鈕\n"
            "   手動選擇其他包含雜亂子資料夾的主目錄。\n\n"
            "2. 輸出位置設定\n"
            "   • 您可以自訂一個新資料夾名稱（預設為 SingleFile）。\n"
            "   • 勾選「直接提取到主目錄」時，程式不會建立新資料夾，\n"
            "     而是將檔案直接移動到您選擇的主目錄下。\n\n"
            "3. 自動清理空白資料夾\n"
            "   開啟此選項後，一旦裡面的唯一檔案被移出，那個變空的舊資料夾\n"
            "   將會被自動刪除，讓您的工作區保持絕對純淨。\n\n"
            "4. 檔案防覆蓋機制\n"
            "   請放心，如果在提取過程中遇到相同名稱的檔案，程式會優雅地\n"
            "   自動加上 (1)、(2) 等編號，絕不覆蓋您的任何資料。"
        )

        # 幫助內容卡片
        text_box = ctk.CTkTextbox(help_window, corner_radius=16, font=ctk.CTkFont(family="Microsoft JhengHei UI", size=14), 
                                  fg_color=("white", "#1C1C1E"), border_width=1, border_color=("#E5E5EA", "#38383A"), 
                                  text_color=("#333333", "#CCCCCC"), wrap="word")
        text_box.pack(padx=35, pady=(0, 25), fill="both", expand=True)
        text_box.insert("0.0", help_text)
        text_box.configure(state="disabled")

        # 關閉按鈕
        close_btn = ctk.CTkButton(help_window, text="了解", width=140, height=44, corner_radius=22, 
                                  command=help_window.destroy, fg_color=("#007AFF", "#0A84FF"), 
                                  hover_color=("#0056B3", "#0064C8"), font=ctk.CTkFont(family="Microsoft JhengHei UI", size=15, weight="bold"))
        close_btn.pack(pady=(0, 35))

    def log(self, message):
        self.log_area.configure(state="normal")
        self.log_area.insert("end", message + "\n")
        self.log_area.see("end")
        self.log_area.configure(state="disabled")
        self.update()

    def clear_log(self):
        self.log_area.configure(state="normal")
        self.log_area.delete("1.0", "end")
        self.log_area.configure(state="disabled")
        self.update()

    def browse_source(self):
        current_dir = self.source_dir.get().strip()
        initial_dir = current_dir if os.path.isdir(current_dir) else "/"
        directory = filedialog.askdirectory(title="選擇目標主目錄", initialdir=initial_dir)
        if directory:
            self.source_dir.set(directory)

    def process_files(self):
        self.clear_log()
        src_path = self.source_dir.get().strip()
        tgt_name = self.target_name.get().strip()
        
        if not src_path or not os.path.isdir(src_path):
            messagebox.showwarning("提示", "請提供有效的主目錄路徑。")
            return
            
        # 決定輸出目錄
        if self.extract_to_root.get():
            target_dir = src_path
        else:
            if not tgt_name:
                messagebox.showwarning("提示", "請輸入輸出資料夾名稱，或勾選「直接提取到主目錄」。")
                return
            target_dir = os.path.join(src_path, tgt_name)
            if not os.path.exists(target_dir):
                try:
                    os.makedirs(target_dir)
                    self.log(f"建立目錄：{target_dir}")
                except Exception as e:
                    messagebox.showerror("錯誤", f"無法建立目錄：{e}")
                    return
                
        moved_count = 0
        empty_folders = []
        
        self.log(f"啟動時間：{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.log(f"處理目錄：{src_path}")
        if self.extract_to_root.get():
            self.log("輸出模式：直接提取到主目錄")
        else:
            self.log(f"輸出目錄：{target_dir}")
        self.log("正在掃描...")
        self.log("-" * 50)
        
        for item in os.listdir(src_path):
            item_path = os.path.join(src_path, item)
            
            # 如果是資料夾，且不是目標資料夾本身，就進行檢查
            if os.path.isdir(item_path) and item_path != target_dir:
                try:
                    files = [f for f in os.listdir(item_path) if os.path.isfile(os.path.join(item_path, f))]
                    subdirs = [d for d in os.listdir(item_path) if os.path.isdir(os.path.join(item_path, d))]
                    
                    if len(files) == 1 and len(subdirs) == 0:
                        source_file = os.path.join(item_path, files[0])
                        dest_file = os.path.join(target_dir, files[0])
                        
                        counter = 1
                        base_name, ext = os.path.splitext(files[0])
                        while os.path.exists(dest_file):
                            new_name = f"{base_name} ({counter}){ext}"
                            dest_file = os.path.join(target_dir, new_name)
                            counter += 1
                            
                        shutil.move(source_file, dest_file)
                        self.log(f"已提取：{files[0]}")
                        moved_count += 1
                        
                        if not os.listdir(item_path):
                            empty_folders.append(item_path)
                except Exception as e:
                    self.log(f"處理 {item} 時發生異常：{e}")
                    
        self.log("-" * 50)
        self.log(f"任務完成。共提取了 {moved_count} 個檔案。")
        
        deleted_count = 0
        if self.delete_empty.get() and empty_folders:
            for folder in empty_folders:
                try:
                    os.rmdir(folder)
                    self.log(f"已清理：{os.path.basename(folder)}")
                    deleted_count += 1
                except Exception as e:
                    self.log(f"無法清理 {folder}：{e}")
            self.log(f"共移除了 {deleted_count} 個空白資料夾。")

        if self.save_log.get():
            log_content = self.log_area.get("1.0", "end-1c")
            log_filename = f"Report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            log_filepath = os.path.join(src_path, log_filename)
            try:
                with open(log_filepath, "w", encoding="utf-8") as f:
                    f.write(log_content)
                self.log(f"\n日誌已匯出至：{log_filepath}")
            except Exception as e:
                self.log(f"\n日誌匯出失敗：{e}")

        # 保持極簡的提示
        msg = f"處理完畢。\n\n提取檔案：{moved_count}"
        if self.delete_empty.get():
            msg += f"\n清理目錄：{deleted_count}"
        if self.save_log.get():
            msg += "\n\n已成功匯出日誌。"
            
        messagebox.showinfo("完成", msg)

if __name__ == "__main__":
    app = SingleFileMoverApp()
    app.mainloop()
