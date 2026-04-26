import os
import sys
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

class FileRenamerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("批次改名助手 (Elegant Edition)")
        self.geometry("760x720")
        self.minsize(700, 640)
        # 背景色設定：淺色模式下使用極淡的灰白色，深色模式下使用純黑
        self.configure(fg_color=("#F5F5F7", "#000000")) 
        
        if getattr(sys, 'frozen', False):
            default_dir = os.path.dirname(sys.executable)
        else:
            default_dir = os.path.dirname(os.path.abspath(__file__))
            
        self.source_dir = tk.StringVar(value=default_dir)
        self.remove_text = tk.StringVar(value="")  
        self.include_subdirs = tk.BooleanVar(value=False)
        self.save_log = tk.BooleanVar(value=False)
        
        self.setup_ui()
        
    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # --- Header (清晰的資訊層次結構) ---
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, padx=40, pady=(40, 20), sticky="ew")
        
        self.header_frame.grid_columnconfigure(1, weight=1)
        
        self.title_container = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        self.title_container.grid(row=0, column=0, sticky="w")

        self.title_label = ctk.CTkLabel(self.title_container, text="批次改名", font=ctk.CTkFont(family="Microsoft JhengHei UI", size=34, weight="bold"), text_color=("#1D1D1F", "#F5F5F7"))
        self.title_label.pack(side="left")
        
        self.subtitle_label = ctk.CTkLabel(self.title_container, text="優雅地刪除檔名中的多餘字眼，保持檔案純粹。", text_color=("#86868B", "#98989D"), font=ctk.CTkFont(family="Microsoft JhengHei UI", size=15))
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

        # 要刪除的字眼
        self.target_label = ctk.CTkLabel(self.settings_frame, text="要刪除的字眼", font=ctk.CTkFont(family="Microsoft JhengHei UI", size=14, weight="bold"), text_color=("#1D1D1F", "#E5E5EA"))
        self.target_label.grid(row=1, column=0, padx=25, pady=(0, 30), sticky="w")
        
        self.target_entry = ctk.CTkEntry(self.settings_frame, textvariable=self.remove_text, height=44, corner_radius=10, border_width=1, border_color=("#D1D1D6", "#48484A"), fg_color=("#F2F2F7", "#1C1C1E"), font=ctk.CTkFont(size=14), placeholder_text="例如：[1080p] 或 (官方完整版)")
        self.target_entry.grid(row=1, column=1, columnspan=2, padx=(0, 25), pady=(0, 30), sticky="ew")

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
        self.subdir_checkbox = ctk.CTkSwitch(self.switches_frame, text="包含所有子資料夾", variable=self.include_subdirs, font=ctk.CTkFont(family="Microsoft JhengHei UI", size=14), progress_color=("#34C759", "#30D158"), button_color=("#FFFFFF", "#FFFFFF"), button_hover_color=("#F2F2F7", "#E5E5EA"))
        self.subdir_checkbox.pack(anchor="w", pady=(0, 12))

        self.log_checkbox = ctk.CTkSwitch(self.switches_frame, text="匯出執行日誌 (.txt)", variable=self.save_log, font=ctk.CTkFont(family="Microsoft JhengHei UI", size=14), progress_color=("#007AFF", "#0A84FF"), button_color=("#FFFFFF", "#FFFFFF"), button_hover_color=("#F2F2F7", "#E5E5EA"))
        self.log_checkbox.pack(anchor="w")

        # Primary Action Button (精緻圓角與細膩微交互)
        self.start_btn = ctk.CTkButton(self.bottom_frame, text="開始改名", command=self.process_files, width=180, height=54, corner_radius=27, font=ctk.CTkFont(family="Microsoft JhengHei UI", size=18, weight="bold"), fg_color=("#007AFF", "#0A84FF"), hover_color=("#0056B3", "#0064C8"))
        self.start_btn.grid(row=0, column=1, sticky="e")

    def show_help(self):
        # 建立一個同等優雅的幫助視窗
        help_window = ctk.CTkToplevel(self)
        help_window.title("使用說明")
        help_window.geometry("540x500")
        help_window.minsize(540, 500)
        
        # 設定為強制回應對話框 (Modal)
        help_window.transient(self)
        help_window.grab_set()

        help_window.configure(fg_color=("#F5F5F7", "#000000"))

        title = ctk.CTkLabel(help_window, text="如何使用批次改名助手", font=ctk.CTkFont(family="Microsoft JhengHei UI", size=22, weight="bold"), text_color=("#1D1D1F", "#F5F5F7"))
        title.pack(pady=(35, 20))

        help_text = (
            "1. 選擇主目錄\n"
            "   程式預設會選取自己所在的資料夾。您也可以手動選擇\n"
            "   其他需要批次改名的資料夾。\n\n"
            "2. 輸入要刪除的字眼\n"
            "   在文字框中輸入您想從檔名中剃除的多餘文字。例如：\n"
            "   輸入「[1080p]」或「- 副本」，程式會自動將檔名中\n"
            "   的所有該字眼清除。\n\n"
            "3. 包含子資料夾\n"
            "   若開啟此選項，程式不僅會修改主目錄下的檔案，還會\n"
            "   深入每一個子資料夾替裡面的檔案改名。\n\n"
            "4. 檔案防覆蓋機制\n"
            "   改名後若發生與現有檔案同名的狀況，程式會自動在檔\n"
            "   名後加上 (1)、(2) 等編號，確保不會覆蓋舊檔。"
        )

        text_box = ctk.CTkTextbox(help_window, corner_radius=16, font=ctk.CTkFont(family="Microsoft JhengHei UI", size=14), 
                                  fg_color=("white", "#1C1C1E"), border_width=1, border_color=("#E5E5EA", "#38383A"), 
                                  text_color=("#333333", "#CCCCCC"), wrap="word")
        text_box.pack(padx=35, pady=(0, 25), fill="both", expand=True)
        text_box.insert("0.0", help_text)
        text_box.configure(state="disabled")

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
        target_text = self.remove_text.get()
        
        if not src_path or not os.path.isdir(src_path):
            messagebox.showwarning("提示", "請提供有效的主目錄路徑。")
            return
            
        if not target_text:
            messagebox.showwarning("提示", "請輸入您想要從檔名中刪除的字眼！")
            return
            
        renamed_count = 0
        
        self.log(f"啟動時間：{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.log(f"處理目錄：{src_path}")
        self.log(f"準備刪除字眼：「{target_text}」")
        self.log("正在掃描檔案...")
        self.log("-" * 50)
        
        # 決定掃描模式
        if self.include_subdirs.get():
            # 遞迴掃描
            for root, dirs, files in os.walk(src_path):
                for file in files:
                    if target_text in file:
                        self._rename_file(root, file, target_text)
                        renamed_count += 1
        else:
            # 僅掃描當前目錄
            for item in os.listdir(src_path):
                item_path = os.path.join(src_path, item)
                if os.path.isfile(item_path):
                    if target_text in item:
                        self._rename_file(src_path, item, target_text)
                        renamed_count += 1
                        
        self.log("-" * 50)
        
        if renamed_count == 0:
            self.log("未找到任何包含該字眼的檔案。")
        else:
            self.log(f"任務完成。共為 {renamed_count} 個檔案重新命名。")
        
        if self.save_log.get():
            log_content = self.log_area.get("1.0", "end-1c")
            log_filename = f"RenameReport_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            log_filepath = os.path.join(src_path, log_filename)
            try:
                with open(log_filepath, "w", encoding="utf-8") as f:
                    f.write(log_content)
                self.log(f"\n日誌已匯出至：{log_filepath}")
            except Exception as e:
                self.log(f"\n日誌匯出失敗：{e}")

        # 提示
        if renamed_count > 0:
            msg = f"處理完畢。\n\n已成功為 {renamed_count} 個檔案改名。"
            if self.save_log.get():
                msg += "\n\n已成功匯出日誌。"
            messagebox.showinfo("完成", msg)
        else:
            messagebox.showinfo("完成", "沒有找到需要改名的檔案。")

    def _rename_file(self, directory, old_filename, text_to_remove):
        new_filename = old_filename.replace(text_to_remove, "")
        
        # 如果替換後檔名變成空白，或是只剩下副檔名
        base_name, ext = os.path.splitext(new_filename)
        if not base_name.strip():
            # 自動給一個預設名稱避免沒有檔名
            base_name = "未命名檔案"
            new_filename = base_name + ext
            
        old_filepath = os.path.join(directory, old_filename)
        new_filepath = os.path.join(directory, new_filename)
        
        # 處理名稱衝突 (防覆蓋)
        if os.path.exists(new_filepath) and old_filepath.lower() != new_filepath.lower():
            counter = 1
            while os.path.exists(new_filepath):
                new_filename = f"{base_name} ({counter}){ext}"
                new_filepath = os.path.join(directory, new_filename)
                counter += 1
                
        try:
            os.rename(old_filepath, new_filepath)
            self.log(f"[{old_filename}] \n -> [{new_filename}]\n")
        except Exception as e:
            self.log(f"重新命名 [{old_filename}] 時發生異常：{e}\n")

if __name__ == "__main__":
    app = FileRenamerApp()
    app.mainloop()