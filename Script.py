import os
import threading
import traceback
import pandas as pd
from glob import glob
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

APP_NAME = "Mesclador de CSVs"
DEFAULT_OUTPUT = "dados_consolidados.csv"

def merge_csv_files_from_list(csv_files, output_path, log_cb=None):
    """
    Lê e concatena uma lista de CSVs em um único CSV.
    """
    if not csv_files:
        raise ValueError("Nenhum arquivo CSV selecionado.")

    dfs = []
    for file in csv_files:
        try:
            # Tenta ler em UTF-8 com BOM; substitui caracteres problemáticos
            df = pd.read_csv(file, encoding="utf-8-sig", encoding_errors="replace")
            if log_cb:
                log_cb(f"Processado: {os.path.basename(file)} (linhas: {len(df)})")
            dfs.append(df)
        except Exception as e:
            if log_cb:
                log_cb(f"[ERRO] Falha ao ler '{file}': {e}")
            raise

    merged_df = pd.concat(dfs, ignore_index=True)
    merged_df.to_csv(output_path, index=False, encoding="utf-8-sig")
    if log_cb:
        log_cb(f"Arquivo consolidado salvo em: {output_path}")
        log_cb(f"Total de linhas: {len(merged_df)}")

def merge_csv_files_from_folder(input_folder, output_path, log_cb=None):
    """
    Lê e concatena todos os CSVs de uma pasta em um único CSV.
    """
    if not os.path.exists(input_folder):
        raise FileNotFoundError(f"A pasta '{input_folder}' não foi encontrada!")

    csv_files = glob(os.path.join(input_folder, "*.csv"))
    if not csv_files:
        raise ValueError(f"Nenhum arquivo CSV encontrado em '{input_folder}'!")

    return merge_csv_files_from_list(csv_files, output_path, log_cb=log_cb)

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry("720x520")
        self.minsize(720, 520)

        self.csv_files = []
        self.input_folder = tk.StringVar(value="")
        self.output_file = tk.StringVar(value=DEFAULT_OUTPUT)
        self.use_manual_files = tk.BooleanVar(value=False)

        self.create_widgets()

    def create_widgets(self):
        pad = {"padx": 8, "pady": 6}

        # Origem
        frm_src = ttk.LabelFrame(self, text="Origem")
        frm_src.pack(fill="x", **pad)

        chk = ttk.Checkbutton(
            frm_src,
            text="Selecionar arquivos manualmente (em vez de uma pasta)",
            variable=self.use_manual_files,
            command=self._toggle_manual_mode
        )
        chk.pack(anchor="w", **pad)

        self.frm_folder = ttk.Frame(frm_src)
        self.frm_folder.pack(fill="x", **pad)
        ttk.Label(self.frm_folder, text="Pasta com CSVs:").pack(side="left")
        self.ent_folder = ttk.Entry(self.frm_folder, textvariable=self.input_folder)
        self.ent_folder.pack(side="left", fill="x", expand=True, padx=6)
        ttk.Button(self.frm_folder, text="Procurar...", command=self._pick_folder).pack(side="left")

        self.frm_files = ttk.Frame(frm_src)
        ttk.Label(self.frm_files, text="Arquivos CSV (múltiplos):").pack(side="left")
        self.lbl_files = ttk.Label(self.frm_files, text="Nenhum arquivo selecionado", width=40)
        self.lbl_files.pack(side="left", fill="x", expand=True, padx=6)
        ttk.Button(self.frm_files, text="Escolher arquivos...", command=self._pick_files).pack(side="left")

        # Destino
        frm_dst = ttk.LabelFrame(self, text="Destino")
        frm_dst.pack(fill="x", **pad)

        frm_out = ttk.Frame(frm_dst)
        frm_out.pack(fill="x", **pad)
        ttk.Label(frm_out, text="Arquivo de saída:").pack(side="left")
        self.ent_output = ttk.Entry(frm_out, textvariable=self.output_file)
        self.ent_output.pack(side="left", fill="x", expand=True, padx=6)
        ttk.Button(frm_out, text="Salvar como...", command=self._pick_output).pack(side="left")

        # Ações
        frm_actions = ttk.Frame(self)
        frm_actions.pack(fill="x", **pad)
        self.btn_merge = ttk.Button(frm_actions, text="Mesclar CSVs", command=self._on_merge_clicked)
        self.btn_merge.pack(side="left")
        self.progress = ttk.Progressbar(frm_actions, mode="indeterminate")
        self.progress.pack(side="left", fill="x", expand=True, padx=8)

        # Log
        frm_log = ttk.LabelFrame(self, text="Log")
        frm_log.pack(fill="both", expand=True, **pad)
        self.txt_log = tk.Text(frm_log, height=12, wrap="word")
        self.txt_log.pack(fill="both", expand=True, padx=6, pady=6)

        self._toggle_manual_mode()

    def log(self, msg):
        self.txt_log.insert("end", msg + "\n")
        self.txt_log.see("end")
        self.update_idletasks()

    def _toggle_manual_mode(self):
        manual = self.use_manual_files.get()
        if manual:
            self.frm_folder.forget()
            self.frm_files.pack(fill="x", padx=8, pady=6)
        else:
            self.frm_files.forget()
            self.frm_folder.pack(fill="x", padx=8, pady=6)

    def _pick_folder(self):
        folder = filedialog.askdirectory(title="Selecione a pasta com arquivos CSV")
        if folder:
            self.input_folder.set(folder)

    def _pick_files(self):
        files = filedialog.askopenfilenames(
            title="Selecione arquivos CSV",
            filetypes=[("Arquivos CSV", "*.csv")]
        )
        if files:
            self.csv_files = list(files)
            shown = ", ".join(os.path.basename(f) for f in self.csv_files[:3])
            if len(self.csv_files) > 3:
                shown += f" ... (+{len(self.csv_files) - 3})"
            self.lbl_files.config(text=shown)

    def _pick_output(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            initialfile=DEFAULT_OUTPUT,
            filetypes=[("CSV", "*.csv")]
        )
        if path:
            self.output_file.set(path)

    def _on_merge_clicked(self):
        out = self.output_file.get().strip()
        if not out:
            messagebox.showwarning(APP_NAME, "Escolha um arquivo de saída.")
            return

        self.btn_merge.config(state="disabled")
        self.progress.start(10)
        self.txt_log.delete("1.0", "end")

        def task():
            try:
                if self.use_manual_files.get():
                    merge_csv_files_from_list(self.csv_files, out, log_cb=self.log)
                else:
                    folder = self.input_folder.get().strip()
                    merge_csv_files_from_folder(folder, out, log_cb=self.log)

                messagebox.showinfo(APP_NAME, f"Concluído!\nArquivo salvo em:\n{out}")
            except Exception as e:
                traceback.print_exc()
                messagebox.showerror(APP_NAME, f"Ocorreu um erro:\n{e}")
            finally:
                self.progress.stop()
                self.btn_merge.config(state="normal")

        threading.Thread(target=task, daemon=True).start()

if __name__ == "__main__":
    app = App()
    app.mainloop()
