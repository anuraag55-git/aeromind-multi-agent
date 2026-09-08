"""AeroMind Gradio UI for simulated drone/site inspection."""

import uuid

import gradio as gr
from langchain.schema import AIMessage

import multi_agent_service
from multi_agent_service import graph

multi_agent_service.local_interactive_mode = False

current_session_id = None


def chatbot(input_text, session_id, messages):
    global current_session_id
    if not session_id or not isinstance(session_id, str):
        session_id = current_session_id if current_session_id else str(uuid.uuid4())
    current_session_id = session_id

    multi_agent_service.local_interactive_mode = True
    config = {"configurable": {"thread_id": session_id}}
    input_message = {"messages": [{"role": "user", "content": input_text}]}
    response_content = ""

    messages.append({"role": "user", "content": input_text})

    for update in graph.stream(input_message, config=config, stream_mode="updates"):
        for _, value in update.items():
            if isinstance(value, dict) and value.get("messages"):
                last_message = value["messages"][-1]
                if isinstance(last_message, AIMessage):
                    response_content = last_message.content

    messages.append({"role": "assistant", "content": response_content})
    return messages


with gr.Blocks(css=".chatbox { background-color: #f0f4f8; border-radius: 10px; padding: 10px; }") as demo:
    gr.Markdown(
        """
        # AeroMind — Multi-Agent Autonomous Inspection Intelligence

        **Simulated drone/site inspection assistant.** This system does NOT control real drones.

        Example requests:
        - *Inspect the north warehouse roof.*
        - *What is the current drone battery?*
        - *Create an inspection mission for the warehouse.*
        - *Is it safe to continue the mission?*
        - *Return the drone to base.*
        """,
        elem_id="header",
    )

    chatbot_display = gr.Chatbot(label="Operator Console", elem_classes=["chatbox"], type="messages")

    with gr.Row():
        user_input = gr.Textbox(
            placeholder="Enter operator command...",
            label="Operator Message",
            lines=1,
        )

    session_id = gr.State(str(uuid.uuid4()))
    messages = gr.State([])

    user_input.submit(
        fn=chatbot,
        inputs=[user_input, session_id, messages],
        outputs=[chatbot_display],
    ).then(lambda: "", inputs=None, outputs=user_input)

demo.launch()
