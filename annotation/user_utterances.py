import json
from pathlib import Path
import streamlit as st

def get_file_name(conv_type: str, task: str, model: str):
    file_name = f"{conv_type}_{task}_{model}.jsonl"
    return file_name.replace("/", "_")

def load_conversations(file_path):
    conversations = []

    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            conversations.append(json.loads(line))

    return conversations

def load_instructions(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)

def show_conversation(full_conversation: dict, sharded_conversation: dict, sharded_instruction: dict):
    for message in full_conversation["trace"]:
        if message["role"] == "user":
            with st.chat_message("user"):
                st.write(f"**user**")
                st.write(message["content"])

    with st.chat_message("assistant"):
        st.write(f"**answer**")
        st.write(sharded_instruction["answer"])

    for message in sharded_conversation["trace"]:
            if message["role"] == "user":
                with st.chat_message("user"):
                    st.write(f"**user**")
                    st.write(message["content"])

def main():
    task = "math"
    model = "Qwen/Qwen3.8-27B"
    script_path = Path(__file__).resolve()
    project_root_path = script_path.parent.parent

    full_conversations_path = project_root_path / "logs" / task / "full" / get_file_name("full", task, model)
    sharded_conversations_path = project_root_path / "logs" / task / "sharded" / get_file_name("sharded", task, model)
    sharded_instructions_path = project_root_path / "data" / "sharded_instructions_600.json"

    full_convsersations = load_conversations(full_conversations_path)
    sharded_conversations = load_conversations(sharded_conversations_path)
    sharded_instructions = load_instructions(sharded_instructions_path)

    st.title("My App")

    if "current_index" not in st.session_state:
        st.session_state.current_index = 0

    st.session_state.sharded_conversations = []
    st.session_state.full_conversations = []
    st.session_state.sharded_instructions = []

    for sharded_conversation in sharded_conversations:
        if not sharded_conversation["is_correct"]:
            st.session_state.sharded_conversations.append(sharded_conversation)

            for full_conversation in full_convsersations:
                if full_conversation["task_id"] == sharded_conversation["task_id"]:
                    st.session_state.full_conversations.append(full_conversation)

            for sharded_instruction in sharded_instructions:
                if sharded_instruction["task_id"] == sharded_conversation["task_id"]:
                    st.session_state.sharded_instructions.append(sharded_instruction)

                    
    current_index = st.session_state.current_index
    total = len(st.session_state.sharded_conversations)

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
    full_conversation = st.session_state.full_conversations[current_index]
    sharded_conversation = st.session_state.sharded_conversations[current_index]
    sharded_instruction = st.session_state.sharded_instructions[current_index]

    st.divider()
    show_conversation(full_conversation, sharded_conversation, sharded_instruction)
    
if __name__ == "__main__":
    main()