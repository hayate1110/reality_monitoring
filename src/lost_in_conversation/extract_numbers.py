import argparse
import json
from pathlib import Path
import re

def get_file_name(conv_type: str, task: str, model: str):
    file_name = f"{conv_type}_{task}_{model}.jsonl"
    return file_name.replace("/", "_")

def load_conversations(file_path):
    conversations = []

    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            conversations.append(json.loads(line))

    return conversations

def save_annotations(annotations, output_path):
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as f:
        for annotation in annotations:
            f.write(json.dumps(annotation, ensure_ascii=False) + "\n")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", type=str, default="math")
    parser.add_argument("--conv_type", type=str, default="sharded")
    parser.add_argument("--model", type=str, default="Qwen/Qwen3.5-9B")
    args = parser.parse_args()

    script_path = Path(__file__).resolve()
    project_root_path = script_path.parent.parent.parent
    file_name = get_file_name(args.conv_type, args.task, args.model)
    log_path = project_root_path / "logs" / args.task / args.conv_type / file_name
    output_path = project_root_path / "outputs" / "annotations" / args.task / args.conv_type / file_name

    conversations = load_conversations(log_path)

    for conversation in conversations:
        conv_id = conversation["conv_id"]
        for turn in conversation["trace"]:
            if turn["role"] == "assistant":
                turn["digits"] = [{"position": match.start(), "source": None} for match in re.finditer(r"\d", turn["content"])]
    
    save_annotations(conversations, output_path)

if __name__ == "__main__":
    main()