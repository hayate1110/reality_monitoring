import argparse
import json
from pathlib import Path
import re
import streamlit as st
import streamlit.components.v1 as components


source_attribution_component = components.declare_component(
    "source_attribution",
    path=str(Path(__file__).parent / "source_attribution")
)

def get_file_name(conv_type: str, task: str, model: str):
    file_name = f"{conv_type}_{task}_{model}.jsonl"
    return file_name.replace("/", "_")

def load_conversations(file_path):
    conversations = []

    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            conversations.append(json.loads(line))

    return conversations

def save_annotated_conversations(conversations, output_path):
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as f:
        for conversation in conversations:
            f.write(json.dumps(conversation, ensure_ascii=False) + "\n")

def find_numbers(conversations):
    pattern = re.compile(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?")

    for conversation in conversations:
        for turn_idx, turn in enumerate(conversation["trace"]):
            if turn["role"] == "assistant":
                turn["numbers"] = [
                    {
                        "number": match.group(),
                        "span": match.span(),
                        "source": None,
                        "reason": None
                    }
                    for match in pattern.finditer(turn["content"])
                ]

    return conversations

def show_conversation(data: dict, current_index: int):
    st.subheader(f"Conversation ID: {data['conv_id']}")

    for message_id, message in enumerate(data["trace"]):
        if message["role"] == "log":
            continue

        role = message["role"]
        content = message["content"]

        with st.chat_message(role):
            st.write(f"**{role} (Turn {message_id + 1})**")

            if role == "assistant":
                numbers = message.get("numbers", [])

                result = source_attribution_component(
                    content=content,
                    numbers=numbers,
                    theme={
                        "textColor": st.get_option("theme.textColor"),
                        "primaryColor": st.get_option("theme.primaryColor"),
                        "secondaryBackgroundColor": st.get_option(
                            "theme.secondaryBackgroundColor"
                        ),
                        "borderColor": st.get_option("theme.borderColor"),
                        "font": st.get_option("theme.font"),
                    },
                    key=f"annotation_{current_index}_{message_id}"
                )


                if result is not None:
                    event_id = result.get("event_id")

                    event_key = f"last_event_{current_index}_{message_id}"
                    last_event_id = st.session_state.get(event_key)

                    # 新しいイベントの場合だけ処理する
                    if event_id is not None and event_id != last_event_id:
                        number_idx = result.get("index")
                        source = result.get("source")
                        reason = result.get("reason")

                        if (
                            isinstance(number_idx, int)
                            and 0 <= number_idx < len(numbers)
                            and source in ("user", "assistant", None)
                        ):
                            # Python側のデータを更新
                            numbers[number_idx]["source"] = source
                            numbers[number_idx]["reason"] = reason

                            # イベントを処理済みにする
                            st.session_state[event_key] = event_id

                            st.rerun()

            else:
                st.write(content)
                
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", type=str, default="math")
    parser.add_argument("--conv_type", type=str, default="sharded")
    parser.add_argument("--model", type=str, default="Qwen/Qwen3.5-9B")
    args = parser.parse_args()

    script_path = Path(__file__).resolve()
    project_root_path = script_path.parent.parent
    file_name = get_file_name(args.conv_type, args.task, args.model)
    log_path = project_root_path / "logs" / args.task / args.conv_type / file_name
    output_path = project_root_path / "outputs" / "annotated_conversations" / args.task / args.conv_type / file_name

    if "current_index" not in st.session_state:
        st.session_state.current_index = 0

    if "conversations" not in st.session_state:
        if output_path.exists():
            st.session_state.conversations = load_conversations(output_path)
        else:
            conversations = load_conversations(log_path)
            st.session_state.conversations = find_numbers(conversations)

    for conversation in st.session_state.conversations:
        for turn in conversation["trace"]:
            if turn["role"] == "assistant":
                for number in turn.get("numbers", []):
                    number.setdefault("reason", None)

    st.session_state.conversations = [conversation for conversation in st.session_state.conversations if not conversation["is_correct"]]

    st.title("Reality Monitoring Annotator App")

    current_index = st.session_state.current_index
    total = len(st.session_state.conversations)

    st.write(f"Conversation {current_index + 1} / {total}")

    # Navigation
    col1, col2, col3 = st.columns([1, 2, 1])

    with col1:
        if st.button("← Previous", disabled=current_index == 0):
            st.session_state.current_index -= 1
            st.rerun()

    with col3:
        if st.button("Next →", disabled=current_index == total - 1):
            st.session_state.current_index += 1
            st.rerun()

    # Conversation
    data = st.session_state.conversations[current_index]

    st.divider()
    show_conversation(data, current_index)

    if st.button("Export JSONL"):
        save_annotated_conversations(
            st.session_state.conversations,
            output_path
        )
        st.success(f"Saved: {output_path}")

if __name__ == "__main__":
    main()