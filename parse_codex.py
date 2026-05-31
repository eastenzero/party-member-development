import json

path = r"C:\Users\Administrator\.codex\sessions\2026\03\22\rollout-2026-03-22T16-25-52-019d14a6-8d08-7432-a052-6eae6aaeebd4.jsonl"
out_path = r"C:\Users\Administrator\Documents\ruanzhu\chat_history.txt"

with open(path, 'r', encoding='utf-8') as f, open(out_path, 'w', encoding='utf-8') as out:
    out.write(f"--- Session: {path} ---\n\n")
    for line in f:
        if not line.strip(): continue
        try:
            obj = json.loads(line)
            if obj.get("type") == "response_item":
                payload = obj.get("payload", {})
                if payload.get("type") == "message":
                    role = payload.get("role")
                    content = payload.get("content", [])
                    text = ""
                    for c in content:
                        if c.get("type") in ["input_text", "output_text"]:
                            text += c.get("text", "")
                    if role == "user":
                        if "<permissions instructions>" not in text and "<environment_context>" not in text and "<INSTRUCTIONS>" not in text:
                            out.write(f"USER SUMMARY:\n{text}\n" + "="*40 + "\n")
                    elif role == "assistant":
                        out.write(f"ASSISTANT (truncated):\n{text[:500]}...\n" + "-"*40 + "\n")
        except:
            pass
