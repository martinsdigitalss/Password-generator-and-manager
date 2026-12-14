"""Optional Tkinter GUI for the Password Generator & Manager."""

import tkinter as tk
from tkinter import ttk, messagebox

from .generator import generate_password, generate_word_password
from .vault import Vault, VaultError


class PasswordManagerGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Password Generator & Manager")
        self.geometry("700x500")

        self.vault_file = tk.StringVar(value="vault.enc")

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True)

        self.gen_frame = ttk.Frame(notebook, padding=12)
        self.vault_frame = ttk.Frame(notebook, padding=12)
        notebook.add(self.gen_frame, text="Generator")
        notebook.add(self.vault_frame, text="Vault")

        self._build_generator_tab()
        self._build_vault_tab()

    # ------------------------------------------------------------------ #
    # Generator tab
    # ------------------------------------------------------------------ #
    def _build_generator_tab(self):
        frame = self.gen_frame

        ttk.Label(frame, text="Length:").grid(row=0, column=0, sticky="w", pady=4)
        self.length_var = tk.IntVar(value=16)
        ttk.Spinbox(frame, from_=4, to=128, textvariable=self.length_var, width=6).grid(
            row=0, column=1, sticky="w", pady=4
        )

        # Generation mode: random characters vs word-like chunks
        ttk.Label(frame, text="Mode:").grid(row=1, column=0, sticky="w", pady=4)
        self.mode_var = tk.StringVar(value="random")
        mode_frame = ttk.Frame(frame)
        mode_frame.grid(row=1, column=1, sticky="w", pady=4)
        ttk.Radiobutton(
            mode_frame, text="Random chars", variable=self.mode_var, value="random"
        ).pack(side="left")
        ttk.Radiobutton(
            mode_frame, text="Word-like", variable=self.mode_var, value="words"
        ).pack(side="left", padx=(12, 0))

        self.var_lower = tk.BooleanVar(value=True)
        self.var_upper = tk.BooleanVar(value=True)
        self.var_digits = tk.BooleanVar(value=True)
        self.var_symbols = tk.BooleanVar(value=True)
        self.var_ambiguous = tk.BooleanVar(value=False)
        self.var_capitalize = tk.BooleanVar(value=False)

        ttk.Checkbutton(frame, text="Lowercase (a-z)", variable=self.var_lower).grid(
            row=2, column=0, sticky="w", pady=2
        )
        ttk.Checkbutton(frame, text="Uppercase (A-Z)", variable=self.var_upper).grid(
            row=3, column=0, sticky="w", pady=2
        )
        ttk.Checkbutton(frame, text="Digits (0-9)", variable=self.var_digits).grid(
            row=4, column=0, sticky="w", pady=2
        )
        ttk.Checkbutton(frame, text="Symbols (!@#...)", variable=self.var_symbols).grid(
            row=5, column=0, sticky="w", pady=2
        )
        ttk.Checkbutton(
            frame, text="Exclude ambiguous (i l 1 L o 0 O)", variable=self.var_ambiguous
        ).grid(row=6, column=0, sticky="w", pady=2)
        ttk.Checkbutton(frame, text="Capitalize chunks", variable=self.var_capitalize).grid(
            row=7, column=0, sticky="w", pady=2
        )

        # Word-mode options
        ttk.Label(frame, text="Word chunks:").grid(row=8, column=0, sticky="w", pady=2)
        self.words_var = tk.IntVar(value=3)
        ttk.Spinbox(frame, from_=1, to=10, textvariable=self.words_var, width=6).grid(
            row=8, column=1, sticky="w", pady=2
        )
        ttk.Label(frame, text="Separator:").grid(row=9, column=0, sticky="w", pady=2)
        self.separator_var = tk.StringVar(value="-")
        ttk.Entry(frame, textvariable=self.separator_var, width=6).grid(
            row=9, column=1, sticky="w", pady=2
        )

        ttk.Button(frame, text="Generate Password", command=self._on_generate).grid(
            row=10, column=0, pady=12
        )

        ttk.Label(frame, text="Password:").grid(row=11, column=0, sticky="w")
        self.password_var = tk.StringVar()
        entry = ttk.Entry(frame, textvariable=self.password_var, width=50, state="readonly")
        entry.grid(row=11, column=1, sticky="we", pady=4)
        ttk.Button(frame, text="Copy", command=self._on_copy).grid(row=11, column=2, pady=4)

        frame.columnconfigure(1, weight=1)

    def _on_generate(self):
        try:
            if self.mode_var.get() == "words":
                password = generate_word_password(
                    words=self.words_var.get(),
                    separator=self.separator_var.get() or "-",
                    min_syllables=2,
                    max_syllables=3,
                    include_digits=self.var_digits.get(),
                    include_symbols=self.var_symbols.get(),
                    capitalize=self.var_capitalize.get(),
                )
            else:
                password = generate_password(
                    length=self.length_var.get(),
                    use_lower=self.var_lower.get(),
                    use_upper=self.var_upper.get(),
                    use_digits=self.var_digits.get(),
                    use_symbols=self.var_symbols.get(),
                    exclude_ambiguous=self.var_ambiguous.get(),
                )
        except ValueError as exc:
            messagebox.showerror("Error", str(exc))
            return
        self.password_var.set(password)

    def _on_copy(self):
        password = self.password_var.get()
        if password:
            self.clipboard_clear()
            self.clipboard_append(password)
            messagebox.showinfo("Copied", "Password copied to clipboard.")

    # ------------------------------------------------------------------ #
    # Vault tab
    # ------------------------------------------------------------------ #
    def _build_vault_tab(self):
        frame = self.vault_frame

        ttk.Label(frame, text="Vault file:").grid(row=0, column=0, sticky="w")
        ttk.Entry(frame, textvariable=self.vault_file, width=40).grid(row=0, column=1, sticky="we", pady=4)

        ttk.Label(frame, text="Service:").grid(row=1, column=0, sticky="w", pady=4)
        self.svc_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.svc_var, width=40).grid(row=1, column=1, sticky="we", pady=4)

        ttk.Label(frame, text="Username:").grid(row=2, column=0, sticky="w", pady=4)
        self.user_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.user_var, width=40).grid(row=2, column=1, sticky="we", pady=4)

        ttk.Label(frame, text="Password:").grid(row=3, column=0, sticky="w", pady=4)
        self.pw_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.pw_var, width=40, show="*").grid(row=3, column=1, sticky="we", pady=4)

        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=8)
        ttk.Button(btn_frame, text="Save Entry", command=self._on_save).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Get Entry", command=self._on_get).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="List Services", command=self._on_list).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Delete Entry", command=self._on_delete).pack(side="left", padx=4)

        self.result_var = tk.StringVar()
        ttk.Label(frame, textvariable=self.result_var, foreground="green").grid(
            row=5, column=0, columnspan=2, sticky="w", pady=8
        )

        frame.columnconfigure(1, weight=1)

    def _ask_master(self, title="Master Password"):
        dialog = tk.Toplevel(self)
        dialog.title(title)
        dialog.transient(self)
        dialog.grab_set()
        ttk.Label(dialog, text="Enter master password:").pack(padx=16, pady=(12, 4))
        var = tk.StringVar()
        entry = ttk.Entry(dialog, textvariable=var, show="*")
        entry.pack(padx=16, pady=4)
        entry.focus()

        result = {}

        def ok():
            result["value"] = var.get()
            dialog.destroy()

        def cancel():
            result["value"] = None
            dialog.destroy()

        btns = ttk.Frame(dialog)
        btns.pack(pady=12)
        ttk.Button(btns, text="OK", command=ok).pack(side="left", padx=6)
        ttk.Button(btns, text="Cancel", command=cancel).pack(side="left", padx=6)

        dialog.bind("<Return>", lambda _e: ok())
        dialog.bind("<Escape>", lambda _e: cancel())
        self.wait_window(dialog)
        return result.get("value")

    def _on_save(self):
        master = self._ask_master("Create/Enter Master Password")
        if master is None:
            return
        vault = Vault(self.vault_file.get())
        try:
            vault.add_entry(
                master,
                self.svc_var.get(),
                self.user_var.get(),
                self.pw_var.get() or self.password_var.get(),
            )
        except VaultError as exc:
            messagebox.showerror("Error", str(exc))
            return
        self.result_var.set("Saved entry for '{}'.".format(self.svc_var.get()))
        messagebox.showinfo("Saved", "Entry for '{}' saved.".format(self.svc_var.get()))

    def _on_get(self):
        master = self._ask_master("Enter Master Password")
        if master is None:
            return
        vault = Vault(self.vault_file.get())
        try:
            entry = vault.get_entry(master, self.svc_var.get())
        except VaultError as exc:
            messagebox.showerror("Error", str(exc))
            return
        if entry is None:
            messagebox.showinfo("Not found", "No entry for '{}'.".format(self.svc_var.get()))
            return
        self.user_var.set(entry.get("username", ""))
        self.pw_var.set(entry.get("password", ""))
        self.result_var.set("Retrieved entry for '{}'.".format(self.svc_var.get()))

    def _on_list(self):
        master = self._ask_master("Enter Master Password")
        if master is None:
            return
        vault = Vault(self.vault_file.get())
        try:
            services = vault.list_services(master)
        except VaultError as exc:
            messagebox.showerror("Error", str(exc))
            return
        if not services:
            messagebox.showinfo("Vault", "Vault is empty.")
            return
        messagebox.showinfo("Services", "\n".join(services))

    def _on_delete(self):
        master = self._ask_master("Enter Master Password")
        if master is None:
            return
        vault = Vault(self.vault_file.get())
        try:
            removed = vault.delete_entry(master, self.svc_var.get())
        except VaultError as exc:
            messagebox.showerror("Error", str(exc))
            return
        if removed:
            self.result_var.set("Deleted entry for '{}'.".format(self.svc_var.get()))
            messagebox.showinfo("Deleted", "Entry for '{}' removed.".format(self.svc_var.get()))
        else:
            messagebox.showinfo("Not found", "No entry for '{}'.".format(self.svc_var.get()))


def main():
    app = PasswordManagerGUI()
    app.mainloop()


if __name__ == "__main__":
    main()
