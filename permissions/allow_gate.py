from utils.logger import log


class AllowGate:
    def request(self, action: dict, risk: int, extra_warning: str = "") -> bool:
        print("\n[ALLOW REQUIRED]")
        if extra_warning:
            print(f"  !! WARNING  : {extra_warning}")
        print(f"  Risk level : {risk}")
        print(f"  Action     : {action.get('type')} / {action.get('action')}")
        data = action.get("data")
        if data:
            preview = str(data)
            if len(preview) > 200:
                preview = preview[:200] + "..."
            print(f"  Data       : {preview}")
        decision = input("Allow? (y/n): ").strip().lower()
        allowed = decision in ("y", "yes", "j", "ja")
        log(f"Allow gate: {'granted' if allowed else 'denied'}", "INFO")
        return allowed

    def confirm_optional(self, action: dict) -> bool:
        print(f"\n[CONFIRM] {action.get('type')} / {action.get('action')}")
        decision = input("Proceed? (y/n, default=y): ").strip().lower()
        if not decision:
            return True
        return decision in ("y", "yes", "j", "ja")
