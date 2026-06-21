"""Phase 1+ – Tkinter chat window."""


class ChatWindow:
    def __init__(self, agent) -> None:
        from tkinter import Tk, Text, Scrollbar, Entry, Button, END, RIGHT, Y, BOTH, X

        self.agent = agent
        self._Tk = Tk
        self._Text = Text
        self._Scrollbar = Scrollbar
        self._Entry = Entry
        self._Button = Button
        self._END = END
        self._RIGHT = RIGHT
        self._Y = Y
        self._BOTH = BOTH
        self._X = X

        self.root = self._Tk()
        self.root.title("LAOS Chat")
        self.root.geometry("700x520")

        self.log = self._Text(self.root, state="disabled", wrap="word")
        self.log.pack(fill=self._BOTH, expand=True, padx=8, pady=8)

        scrollbar = self._Scrollbar(self.log)
        scrollbar.pack(side=self._RIGHT, fill=self._Y)
        self.log.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.log.yview)

        self.entry = self._Entry(self.root)
        self.entry.pack(fill=self._X, padx=8, pady=(0, 8))
        self.entry.bind("<Return>", self._handle_send)

        self.send_button = self._Button(self.root, text="Send", command=self._handle_send)
        self.send_button.pack(padx=8, pady=(0, 8))

        self._append("LAOS Chat ready. Type a command or 'help'.")

    def _append(self, text: str) -> None:
        self.log.config(state="normal")
        self.log.insert(END, text + "\n")
        self.log.config(state="disabled")
        self.log.see(END)

    def _handle_send(self, event=None) -> None:
        text = self.entry.get().strip()
        if not text:
            return
        self.entry.delete(0, END)
        self._append(f"You: {text}")
        for response in self.agent.process_input(text):
            self._append(response)
            if response.strip().lower() in ("goodbye.", "goodbye"):
                self.root.destroy()
                return

    def run(self) -> None:
        self.root.mainloop()


def launch(agent) -> None:
    ChatWindow(agent).run()
