"""Phase 4 – desktop overlay."""


def launch(text: str = "LAOS") -> None:
    try:
        from tkinter import Tk, Label
    except ImportError as exc:
        raise RuntimeError("Tkinter is not installed") from exc
    except Exception as exc:
        raise RuntimeError(f"Unable to initialize overlay UI: {exc}") from exc

    root = Tk()
    root.attributes("-topmost", True)
    root.overrideredirect(True)
    root.geometry("320x80+20+20")
    root.config(bg="#1a1a1a")

    label = Label(
        root,
        text=text,
        fg="#f0f0f0",
        bg="#1a1a1a",
        font=("Segoe UI", 16, "bold"),
        wraplength=300,
        justify="center",
    )
    label.pack(fill="both", expand=True, padx=12, pady=12)

    root.mainloop()
