import os
import re

UI_DIR = r"c:\Users\Administrator\Documents\ruanzhu\PartyFlow\partycheck\ui"

# List of all emojis used in the project strings
emojis_to_remove = [
    "📊", "📋", "⚠️", "📤", "🔄", "📈", "🔍", "📁", "🕐", "📉", "✅", "👥", "🔴", "🟡", "🔵", "📝", "🔧", "📄", "📥", "⚙️", "📅", "🏆", "📂", "ℹ️", "❌",
    "⏳", "💡", "📏", "👤", "🚀", "💾"
]

def clean_file(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    # Special handling: Some emojis had spaces before or after them, remove those alongside the emoji.
    for emoji in emojis_to_remove:
        # Match emoji with optional surrounding spaces, but be careful not to merge unrelated words.
        # Simple string replacement is safer.
        content = content.replace(f" {emoji} ", "")
        content = content.replace(f"{emoji} ", "")
        content = content.replace(f" {emoji}", "")
        content = content.replace(emoji, "")

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Cleaned {filepath}")

for root, dirs, files in os.walk(UI_DIR):
    for file in files:
        if file.endswith(".py"):
            clean_file(os.path.join(root, file))

print("All emojis removed successfully!")
